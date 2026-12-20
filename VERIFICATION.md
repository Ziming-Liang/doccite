# Verification record

- **Candidate identifier:** Core implementation `d7d24f3`; snapshot upstream `bf66a99f6773d0df1946f966f28df46e65737af8`
- **Input sources:** `data/snapshot.json`, `data/questions.json`, `data/support.json`, `data/honest.json`, `data/break.json`; synthetic candidates, public source excerpts
- **Environment and exact commands:** macOS, Python 3.12.16 and Git; [pasted terminal output](reports/honest-run.md#terminal-transcript)
- **Acceptance criteria:** Both declared benchmark outcomes agree for every row. Invalid cited claims stay out of accepted answers. A valid new tuple goes to review. An altered excerpt with an unchanged digest produces no findings.
- **Expected result:** `B01` resolves and is rejected for lack of support. `B02` fails the range check. `B03` goes to review. Snapshot corruption blocks the entire run.
- **Observed result:** 10 regression tests passed; agreement was 12/12 and 6/6. The drift attempt exited 2 and returned an empty findings list. [Run and drift evidence](reports/honest-run.md)
- **Checks that failed and subsequent revision:** The first static Frictional run suggested a root license notice and explicit install commands. Both were added. Local container validation remains unavailable on this Mac.
- **Shared assumptions:** Example authors selected the cases and wrote the support labels. Fixture agreement checks the rule and supplies no independent estimate of evaluator accuracy.
- **Remaining limits:** Unseen entailment, generalization and current live model behavior are unmeasured; privacy checks cover known patterns and paths.
- **Automated checker:** Codex ran tests, audited pinned text and exercised the failure path.
- **Handoff owner:** The student reviewed the judgments, candidate tree and evidence and signed the attestation on 2026-12-20.
