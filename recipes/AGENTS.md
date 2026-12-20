# DocCite agent instructions

## 1. Executive summary

Audit whether a documentation answer's citation resolves to exact snapshot text and whether the reviewed claim is supported in context. Treat verdicts as scoped to the frozen benchmark and preserve the human review decision for unlabeled tuples.

## 2. Required reads

1. Read `README.md` and `recipes/doccite.card.md`.
2. Read `data/README.md` for the snapshot's immutable source and offset conventions.
3. Read `data/questions.json` and `data/support.json` before interpreting labels.
4. Read `docs/attestation.md` and the most recent `RUN_LOG.md` entries before publishing derived numbers.

## 3. Phase gates

| Gate | Pass condition | Failure path |
| --- | --- | --- |
| Privacy | The Git index contains only regular UTF-8 text files and no matched credential patterns or prohibited paths | Stop the run. Inspect locally without echoing the blocked file or its contents. Rerun after human review and correction. |
| Honesty | Snapshot checksums and schema are valid, reference citations resolve, and the selected fixture agrees with predeclared expected outcomes | Stop. Inspect the changed input and run the tests. Have a human review any source or label correction. |
| Evidence | Write the JSON audit and append a run entry | Exit 2 if writing fails. Restore repository write access and rerun to produce a complete pair. |
| Publication | Reconcile published counts with one audit report and obtain the human attestation | Withhold the publication and document the missing evidence. |

## 4. Primary stored tools

Use `src/doccite.py` for verification and audits. Use `tests/test_doccite.py` for regression tests. Generate all run counts with the stored audit implementation.

## 5. Workflow

Run the following from the Git checkout root.

```sh
python3 -m unittest discover -s tests -v
python3 -m src.doccite verify
python3 -m src.doccite audit --suite honest
python3 -m src.doccite audit --suite break
```

Read both generated JSON reports from the terminal paths. Inspect the evidence for H08 and B01. Verify that an authentic quote can still fail to support its associated claim. Verify that B02 fails binding despite a quote that appears in the excerpt. Send B03 for human review.

To audit one external response, confirm the content is public or synthetic and save a single object matching the fixture's `candidate` field. Run `python3 -m src.doccite audit --candidate /path/to/public.json`. Preserve review status when the support ledger has no exact match. Keep benchmark metrics null for this mode.

## 6. Output contract

Preserve the candidate's question identifier, response kind, claim, citation keys, and quote. Report the baseline, exact-range status, authored support label or review status, and decision separately. Use `accept`, `reject`, or `review` for the decision. Record the pinned source URL and excerpt digest when the named source exists. Report counts with their exact denominators. Leave metrics null and rows empty when a required gate fails.

## 7. Verification checks

Check every run's gate statuses and exit code. Match metric totals to the report rows. Check each apparent false accept against its authored fixture validity. Exclude refusals and unlabeled answers from the invalid-answer denominator. Open the upstream pinned source for any disputed case.

## 8. Logging rules

Let the CLI append its own run entry. Preserve the literal terminal evidence for published summaries. Record substantive work and blocked paths in `FRICTIONAL.md` as they happen. Use this entry format.

```text
## YYYY-MM-DD — decision or failure
Observed result
Action and outcome
Command or evidence reference
```

## 9. Stop conditions

Stop on a failed gate, an unresolvable reference, stale source provenance, unexpected output fields, or an attempt to publish an unlabeled case as supported. Escalate semantic disputes and final attestation to a human. Keep private material out of project inputs, logs, and commits.
