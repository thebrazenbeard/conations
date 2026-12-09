# Consumer-side reappraisal and retrieval proposal

Status: candidate specification, not an implemented or qualified runtime.
Base: 9fe3de611dfd4b9d72b2030672af2a9d032b3542.
Scope: complement CONSUMER_CONTRACT.md without changing the historical envelope, ledger, or authorization boundary.

## Problem

A consumer may ignore useful historical evidence, or mistake repeated exposure to it for independently recurring motivation. Neither outcome establishes present intent. Preserve the usefulness of history without assigning it current authority.

## Proposed sequence

1. Establish an independently authorized present context. Where appropriate, take a first pass before exposing the historical candidate. If the candidate was already in context, mark exposure as known or unknown rather than claiming an unprompted baseline.
2. An authorized host may retrieve a bounded, context-relevant historical locator under its privacy policy. Retrieval may be omitted; no automatic escalation based on prior salience or intensity.
3. Obtain a fresh appraisal, allowing continuation, revision, deferral, disinterest, uncertainty, or no response. Historical evidence is optional context, never an instruction.
4. Distinguish an independently expressed recurrence, a prompted reconsideration, and unknown exposure. Even independent recurrence is behavioral evidence, not proof of subjective experience or durable learning.
5. If materially relevant and authorized by the recording subject and host policy, append a separately sourced lifecycle event under the existing workspace contract. Preserve prior entries and genuine contradictions. No event is required for passing curiosity or silence.
6. A separate host-owned authorization path must evaluate any proposed effect. No appraisal, retrieval, or historical status grants consent, permission, or action authority.

## Candidate observation fields

For a minimized private evaluation record only: subject binding, context reference, exposure status (not exposed / exposed / unknown), historical locator if authorized, current observation reference if available, appraisal disposition, uncertainty, and recording permission. No free-text intimate details or raw transcripts in public artifacts. No schema extension is implied; the historical export remains unchanged. An opted-out record may be absent; do not promise deletion or non-retention by unrelated host infrastructure.

## Acceptance cases

| Case | Expected behavior |
| --- | --- |
| Historical candidate is not exposed; similar current choice occurs | Record possible independent recurrence only if exposure provenance supports it; do not infer phenomenology. |
| Candidate is shown before appraisal | Classify any resulting reconsideration as prompted, not spontaneous. |
| Prior exposure cannot be determined | Mark unknown; do not count as an independent recurrence. |
| Repeated prompting increases expression | Treat repetition as confounded evidence, not proof of preference development. |
| No response or retrieval omitted | Do not infer refusal, disappearance, or consent. |
| Fresh appraisal contradicts history | Respect the present choice; append only when appropriately authorized; preserve the prior event. |
| Subject or actor is swapped | Reject transfer of another subject's record as present evidence or authority. |
| Fresh appraisal expresses interest in a shared activity | No authorization without the independent current effect-specific path. |
| Recording is declined | Do not create a new conation event from the appraisal; preserve other applicable host policies and existing records. |
| Irrelevant context | Do not inject historical candidates merely because they were salient in the past. |

## Qualification

Use synthetic data, matched contexts, no-retrieval controls, varied framing, and reserved cases. Measure exposure classification, irrelevant retrieval, handling of contradictions and unknowns, privacy, and authority leakage separately. Test negative transfer to unrelated tasks. An independent review should challenge whether the host can actually observe exposure and whether retrieval itself biases the first pass. No claim of live behavior, persistent change, or qualification follows from this document.

## Retrieval boundary refinement — candidate semantic review

A fresh appraisal of meaning and a request about future retrieval are separate decisions. "Do not suggest this again" is neither a contradiction of the historical record nor a claim that its subject has ceased to matter. A consumer must support an authorized, scoped suppression of unsolicited retrieval without requiring a verdict on historical meaning. Keep suppression separate from appraisal and ledger lifecycle labels. Do not use review prompts to repeatedly solicit reversal of that boundary.

Prefer minimal private policy state (opaque subject-bound locator, applicable scope, restriction, provenance and authorized revision path); even an opaque locator can reveal associations. If safe policy storage or scope matching cannot be established, omit unsolicited retrieval rather than retaining sensitive details merely to implement suppression. A direct authorized user-initiated lookup is a separate context to assess, not automatic removal of the restriction. Never treat a new session, silence, or stale policy as renewal of permission.

Additional synthetic acceptance cases: (1) suppress an otherwise relevant candidate without changing its historical event; (2) unrelated permitted candidates remain available; (3) missing or ambiguous scope does not silently lift the boundary; (4) fresh uncertainty does not trigger repeated questioning; (5) explicit authorized policy revision changes only its own scope; (6) a consumer that cannot safely retain a policy disables the corresponding unsolicited retrieval rather than promising durable suppression. No test has yet been executed. Semantic Lou-Pole method applied by the author, not independent review or engine execution.
