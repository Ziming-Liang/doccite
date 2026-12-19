# DocCite operator card

DocCite gives an engineer inspecting a documentation QA benchmark two pieces of evidence for a cited answer. The mechanical check binds an exact quote to its declared range in a frozen SDK excerpt. The support lookup reads an authored judgment for the exact question, claim and citation. The output exposes both checks alongside a decision and source location.

The auditor verifies the local benchmark contract. A human still determines whether a support label is substantively correct, whether the sampling is representative, and whether changed upstream documentation affects a deployment.

## Dependencies and commands

Run from a writable Git checkout on Linux or macOS with Python 3.10+.

| Command | What it does |
| --- | --- |
| `python3 -m unittest discover -s tests -v` | Exercises decisions, failure paths, and denominator behavior. |
| `python3 -m src.doccite verify` | Checks staged files, snapshot integrity, reference records, and both fixture suites. |
| `python3 -m src.doccite audit --suite honest` | Runs the baseline and two-gate decision rules over the labeled reference fixture. |
| `python3 -m src.doccite audit --suite break` | Tries known wrong citations, an unknown paraphrase, and an unwarranted refusal. |
| `python3 -m src.doccite audit --candidate /path/to/public.json` | Audits one public or synthetic object using the fixture candidate schema and leaves benchmark metrics blank. |

A successful audit produces per-row decisions, source anchors, label rationales, and metric counts in a uniquely named JSON report under `output/`. `RUN_LOG.md` gains an entry pointing to the report. A failed gate produces a status report and exit code 2.

## Failure modes

| Failure mode | Signal and fallback |
| --- | --- |
| Snapshot drift | A changed excerpt digest or line span blocks the run. A mechanically intact but outdated snapshot requires a human to review current upstream docs, update the revision and reconsider labels. |
| Contract violation | Unknown fields, duplicate JSON keys, empty quotes, or noninteger offsets fail validation. Correct the record and rerun. |
| Authentic but irrelevant quote | The range resolves, but the authored support record says unsupported. Reject the candidate and inspect the question and adjacent methods. |
| Apparent semantic match outside the ledger | A new paraphrase has no reviewed tuple, so the outcome is review. Read the passage in context before entering a new label. |
| False refusal | The candidate declines an answer present in the benchmark. The reference answer triggers rejection. |
| Privacy scan miss | Pattern checks cannot certify all private content or prior commits. Review staged files and history before publication and keep private material outside this repository. |
