"""Read-only, deliberately non-authoritative exports of dated conation evidence.

This is a repository-index validator, not a desire detector or runtime bridge.
It cannot grant consent, tasks, permissions, or volition activation.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path


import utils.transport
import utils.session
EVENT_KINDS = frozenset({"ADD", "REVISE", "CONTRADICT", "REVOKE", "COMPLETE", "REVIEW"})
EVENT_PATH = re.compile(r"^events/(?P<day>\d{4}-\d{2}-\d{2})/[a-z0-9][a-z0-9-]*\.md$")
INDEX_LINK = re.compile(
    r"^[ ]{0,3}\[[^\[\]\\]+\]\((?:\./)?"
    r"(?P<path>events/\d{4}-\d{2}-\d{2}/[a-z0-9][a-z0-9-]*\.md)\)[ \t]*$"
)
FENCE_OPEN = re.compile(r"^[ ]{0,3}(?P<marks>`{3,}|~{3,})(?P<info>.*)$")
FENCE_CLOSE = re.compile(r"^[ ]{0,3}(?P<marks>`+|~+)[ \t]*$")
BLOCKQUOTE = re.compile(r"^[ ]{0,3}(?:[-+*][ \t]+)?>")
HTML_MARKUP = re.compile(r"<!--|<(?:/?[A-Za-z]|![A-Za-z\[]|\?)")
FIELDS = {"Observed/recorded", "Event", "Subject", "Current status"}


class ManifestError(ValueError):
    """The repository history cannot be faithfully indexed from this checkout."""


def _index_links(text: str) -> set[str]:
    """Recognize standalone Markdown index links, never code or link-like prose.

    This index is deliberately plain Markdown only. Raw HTML is rejected,
    not approximated by a partial and potentially bypassable HTML parser.
    """
    links: set[str] = set()
    fence_mark: str | None = None
    fence_size = 0
    inline_ticks = 0

    def escaped(line: str, index: int) -> bool:
        prior = index - 1
        while prior >= 0 and line[prior] == "\\":
            prior -= 1
        return (index - 1 - prior) % 2 == 1

    def update_inline_code_state(line: str, current: int) -> int:
        cursor = 0
        while cursor < len(line):
            if line[cursor] != "`" or escaped(line, cursor):
                cursor += 1
                continue
            end = cursor
            while end < len(line) and line[end] == "`":
                end += 1
            count = end - cursor
            if current == 0:
                current = count
            elif current == count:
                current = 0
            cursor = end
        return current

    for line in text.splitlines():
        if fence_mark is not None:
            close = FENCE_CLOSE.fullmatch(line)
            if (close and close["marks"][0] == fence_mark
                    and len(close["marks"]) >= fence_size):
                fence_mark = None
                fence_size = 0
            continue
        if inline_ticks == 0:
            opener = FENCE_OPEN.fullmatch(line)
            if opener and (opener["marks"][0] != "`" or "`" not in opener["info"]):
                fence_mark = opener["marks"][0]
                fence_size = len(opener["marks"])
                continue
        if HTML_MARKUP.search(line):
            raise ManifestError("raw HTML markup is unsupported in EVENT_INDEX.md")
        if BLOCKQUOTE.match(line) or line.startswith(("    ", "\t")):
            continue
        was_code = inline_ticks != 0
        inline_ticks = update_inline_code_state(line, inline_ticks)
        if was_code or inline_ticks:
            continue
        match = INDEX_LINK.fullmatch(line)
        if match:
            links.add(match["path"])
    return links


def _read_regular(path: Path) -> tuple[str, bytes]:
    if path.is_symlink():
        raise ManifestError(f"symlink is not allowed: {path}")
    if not path.is_file():
        raise ManifestError(f"missing regular file: {path}")
    try:
        raw = path.read_bytes()
        return raw.decode("utf-8"), raw
    except UnicodeError as exc:
        raise ManifestError(f"invalid UTF-8: {path}") from exc


def _header_fields(text: str, path: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for line in text.splitlines():
        if line.startswith("## "):
            break
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        if key not in FIELDS:
            continue
        if key in fields:
            raise ManifestError(f"duplicate {key!r} in {path}")
        fields[key] = value.strip()
    missing = FIELDS - fields.keys()
    if missing or any(not fields[k] for k in FIELDS):
        raise ManifestError(f"missing required event fields in {path}: {sorted(missing)}")
    if not re.search(r"(?m)^## Provenance\s*$", text):
        raise ManifestError(f"missing provenance section in {path}")
    if fields["Event"] not in EVENT_KINDS:
        raise ManifestError(f"unsupported event type in {path}: {fields['Event']!r}")
    return fields


def _build_manifest_unchecked(
    root: Path, *, include_path: bool, include_subject: bool, include_status: bool
) -> dict[str, object]:
    """Validate source events with detailed local diagnostics (private data)."""
    try:
        root = Path(root).resolve()
    except RuntimeError as exc:
        # A self-referential root symlink raises RuntimeError, not OSError.
        # Keep the original path available only to explicit local diagnostics.
        raise ManifestError(f"repository root resolution failed: {root}") from exc
    event_root = root / "events"
    if event_root.is_symlink():
        raise ManifestError(f"symlink is not allowed: {event_root}")
    if not event_root.is_dir():
        raise ManifestError(f"missing event directory: {event_root}")
    for candidate in event_root.rglob("*"):
        if candidate.is_symlink():
            raise ManifestError(f"symlink is not allowed: {candidate}")
    index, _ = _read_regular(root / "EVENT_INDEX.md")
    links = _index_links(index)
    events: list[dict[str, str]] = []
    found: set[str] = set()
    for file in sorted(event_root.rglob("*.md")):
        path = file.relative_to(root).as_posix()
        match = EVENT_PATH.fullmatch(path)
        if match is None:
            raise ManifestError(f"unexpected event file path: {path}")
        try:
            date.fromisoformat(match["day"])
        except ValueError as exc:
            raise ManifestError(f"invalid event date: {path}") from exc
        content, raw = _read_regular(file)
        fields = _header_fields(content, path)
        # A date prefix must have a boundary: `YYYY-MM-DDjunk` is not the
        # indexed day. A bare day or delimited time/detail is allowed, but
        # the remainder is not independently parsed or authenticated.
        recorded = fields["Observed/recorded"]
        if not (recorded == match["day"] or recorded.startswith(
            (match["day"] + "T", match["day"] + " ")
        )):
            raise ManifestError(f"event date disagrees with observed/recorded: {path}")
        entry = {
            "event_date": match["day"],
            "event_type": fields["Event"],
            "content_sha256": hashlib.sha256(raw).hexdigest(),
            "status_currentness": "historical_only",
        }
        if include_path:
            entry["path"] = path
        if include_subject:
            entry["subject"] = fields["Subject"]
        if include_status:
            entry["recorded_status"] = fields["Current status"]
        events.append(entry)
        found.add(path)
    missing = found - links
    if missing:
        raise ManifestError(f"event not indexed: {sorted(missing)}")
    stale = links - found
    if stale:
        raise ManifestError(f"index links without event files: {sorted(stale)}")
    return {
        "schema": "conations.history.v1",
        "currentness": "history_only",
        "effect_authority": "none",
        "activation": "fresh_reappraisal_required",
        "events": events,
    }


# Error categories deliberately contain no file names, header values, or user
# prose. A path disclosure choice never grants permission for other diagnostics.
_ERROR_CATEGORIES = (
    ("repository root resolution failed", "repository root resolution failed"),
    ("raw HTML markup", "raw HTML markup"),
    ("symlink is not allowed", "symlink is not allowed"),
    ("missing regular file", "missing regular file"),
    ("invalid UTF-8", "invalid UTF-8"),
    ("duplicate ", "duplicate event header"),
    ("missing required event fields", "missing required event fields"),
    ("missing provenance section", "missing provenance section"),
    ("unsupported event type", "unsupported event type"),
    ("missing event directory", "missing event directory"),
    ("unexpected event file path", "unexpected event file path"),
    ("invalid event date", "invalid event date"),
    ("event date disagrees", "event date disagrees with recorded date"),
    ("event not indexed", "event not indexed"),
    ("index links without event files", "index links without event files"),
)


def _safe_diagnostic(exc: BaseException) -> str:
    if isinstance(exc, ManifestError):
        for prefix, category in _ERROR_CATEGORIES:
            if str(exc).startswith(prefix):
                return category
        return "invalid conation manifest"
    return "I/O error validating conation manifest"


def build_manifest(
    root: Path, *, include_path: bool = False, include_subject: bool = False,
    include_status: bool = False, include_diagnostics: bool = False,
) -> dict[str, object]:
    """Return historical evidence metadata with independent disclosure gates.

    The default also redacts validation errors; choosing to disclose a path
    does not disclose event prose through exceptions. Explicit local diagnostic
    mode is separate and must never be treated as safe to replicate remotely.
    """
    # Python annotations do not enforce boolean parameters at runtime. Truthy
    # strings such as "false" must not opt into private field disclosure.
    if any(type(flag) is not bool for flag in (
        include_path, include_subject, include_status, include_diagnostics,
    )):
        raise ManifestError("invalid disclosure option")
    try:
        return _build_manifest_unchecked(
            root, include_path=include_path, include_subject=include_subject,
            include_status=include_status,
        )
    except (ManifestError, OSError, UnicodeError) as exc:
        if include_diagnostics:
            raise
        category = _safe_diagnostic(exc)
    # Raise outside the except scope: Python otherwise attaches the original
    # sensitive exception as __context__ even with `raise ... from None`.
    raise ManifestError(category)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "export"))
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument(
        "--include-path", action="store_true",
        help="Explicitly include descriptive event paths in an export.",
    )
    parser.add_argument(
        "--include-subject", action="store_true",
        help="Explicitly include source subject text in an export (local stdout only).",
    )
    parser.add_argument(
        "--include-status", action="store_true",
        help="Explicitly include recorded status text in an export (local stdout only).",
    )
    parser.add_argument(
        "--include-diagnostics", action="store_true",
        help="Local-only detailed validation errors, potentially exposing private content.",
    )
    args = parser.parse_args(argv)
    if (args.include_path or args.include_subject or args.include_status) and args.action != "export":
        parser.error("--include-path, --include-subject and --include-status require export")
    try:
        manifest = build_manifest(
            args.root, include_path=args.include_path,
            include_subject=args.include_subject, include_status=args.include_status,
            include_diagnostics=args.include_diagnostics or args.action == "check",
        )
    except ManifestError as exc:
        print(f"Conation history index INVALID: {exc}", file=sys.stderr)
        return 2
    if args.action == "check":
        print(f"Conation history index valid: {len(manifest['events'])} event(s); no currentness inferred")
    else:
        print(json.dumps(manifest, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
