# Verified-data attestation

The automated verification receipt is in the [honest-run report](../reports/honest-run.md). The human signer should inspect the committed tree, review the source and support judgments, and confirm the scope before signing. The signed review appears below.

## Output boundary

| Output | Classification | Evidence and how to reproduce |
| --- | --- | --- |
| `run_id`, `time_utc`, report path | Local evidence | UTC system clock and unique identifier from `src/doccite.py`; the same identifier is in the JSON filename and `RUN_LOG.md`. |
| `suite`, fixture `id`, `question_id`, `candidate` (kind, claim, citation ID, start, end, quote), `reference_validity`, `expected_baseline`, `expected_decision`, `note` | Record for fixtures. User input for a supplied candidate. | The fixture fields come verbatim from `data/honest.json` and `data/break.json`. Candidate claims are assertions provided to the audit. Offsets are zero-based code points with an exclusive end. Reference validity and expectations are authored judgments stored before grading. |
| `prompt` | Record or missing | `question_id` selects an entry in `data/questions.json`. A new ID has no known question text. |
| `snapshot_commit`, `source.url`, `source.excerpt_sha256` | External source and local evidence | `data/snapshot.json` binds upstream repository, revision, file, line range, excerpt and UTF-8 SHA-256. The report renders those fields and a link when the passage exists. |
| `baseline`, `mechanical` | Script output | `mechanical()` checks substring membership, then the declared range and verbatim quote. Refusals carry no citation. |
| `support`, `support_basis` | Model inference reviewed by the signer, record lookup, or missing | `adjudicate()` joins against `data/support.json` on question, exact claim, passage, start, end and quote. For refusals it uses the reference answer and rationale in `data/questions.json`. Labels were drafted with Codex, which makes them model inference, and the signer reviewed all 14 before signing. Unknown tuples carry no support rationale and go to review. |
| `decision`, `matches_expected` | Script output | `adjudicate()` maps the mechanical result and available support record to accept, reject or review. `grade_suite()` compares the baseline and final decisions with declared fixture expectations. Agreement checks implementation behavior on the authored suite. |
| `metrics`, `fixture_rows`, `expected_matches` | Script output or missing | `metrics()` counts fixture rows and rows whose baseline and two-gate decisions agree with both stored expectations. The entire metrics object is null for a supplied candidate or a blocked run. |
| `known_invalid_answer_rows`, `substring_only_false_accepts`, `two_gate_false_accepts` | Script output | `metrics()` filters for an answer with reference validity `invalid`, then counts the respective rules' accept decisions over that set. Refusals and unlabeled answers are outside the denominator. |
| `accepted_answer_rows`, `accepted_refusal_rows`, `human_review_rows` | Script output | `metrics()` counts by decision and candidate kind. Each counted row is present in the audit. |
| `status`, `privacy_gate`, `honesty_gate`, `error`, console PASS/FAIL and exit code | Script output and local evidence | Run `python3 -m src.doccite verify` and both audit suites. The `audit` report stores gate statuses and a sanitized error description if blocked. A failed output write also returns a nonzero status. |
| Production accuracy, reviewer agreement and semantics on novel claims | Missing | The project measures the authored fixtures and exposes unresolved claims for human review. It makes no model calls. |

## Ethics gate

The Git-index gate checks staged paths and UTF-8 blobs for prohibited paths, binary content and credential patterns. The use of public excerpts and synthetic case content can be reviewed from the tracked tree. Pattern matching cannot establish the absence of every identifier, irreversible disclosure in another repository, or sensitive material submitted by a caller. The signer should inspect the staged tree, history and intended external destination.

The honesty gate checks fixture schema, excerpt digests and agreement with declared fixture outcomes. Unknown support stays in review. For the deliberate failure path and the measured fractions, see the [transcript and analysis](../reports/honest-run.md).

## Human review

Status: signed.

- Reviewer and date: Ziming Liang, 2026-12-20.
- Reviewed commit: `54b39cb648bd504d9e14800ccf8ff042b9d05da4`
- Attestation: I inspected the reviewed commit and its evidence. The reported results describe the stated fixtures, and I approved the privacy and evidence boundaries for submission.
