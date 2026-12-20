# Honest run and deliberate breaks

Executed on 2026-12-19 with Python 3.12.16 on macOS. Candidate responses are authored public or synthetic fixtures. The source is a frozen extract of public SDK documentation. This run used no model sign-in or API key.

## Plausibility audit

- Exact citation and authored support. `H01` points to the actual `pip install anthropic` text and passes both checks.
- Real pointer, unsupported conclusion. `H08` and `H09` pass substring and exact-range checks and fail support. A reviewer can open the pinned source and read the rationale in `data/support.json`.
- Hard failures and refusals. The bad quote in `H10` never reaches support. `H11` and `H12` pass as warranted refusals on questions beyond the excerpt set.
- Deliberate substitution. `B01` keeps the correct claim about `client.messages.count_tokens` and cites the adjacent `client.messages.create` method. The quote is present at the declared range, but the method on the cited line names a different operation. The support check rejects it.
- Deliberate range shift. `B02` moves the range by one character and preserves the quote. Substring accepts it. The range gate rejects it and support is `not_evaluated`.
- Novel phrasing. `B03` supplies a plausible paraphrase with an exact citation. The judgment ledger has no exact match. The audit returns `review`.

The honest suite has **3 known-invalid answers**. The substring baseline accepted `H08` and `H09`, so its false-accept fraction is **2/3**. The two-gate rule accepted none, for **0/3**. The break suite has **4 known-invalid answers** (`B01`, `B02`, `B05`, `B06`). The corresponding results are **3/4** and **0/4**. The unknown paraphrase and the unwarranted refusal are outside the invalid-answer denominator. The honest and break outcomes agreed with both stored per-case expectations in **12/12** and **6/6** cases.

The fixture records and checksum manifest make these decisions inspectable. Correctness on novel claims, agreement between reviewers, and the behavior of a live model remain unmeasured. The support ledger is a Codex-authored set of judgments, reviewed by the student before signing the attestation.

## Terminal transcript

```text
$ python3.12 --version
Python 3.12.16
$ python3.12 -m unittest discover -s tests -v
test_candidate_privacy_scan_tests_decoded_text (test_doccite.AuditTests.test_candidate_privacy_scan_tests_decoded_text) ... ok
test_candidate_review_has_no_benchmark_metrics_or_input_path (test_doccite.AuditTests.test_candidate_review_has_no_benchmark_metrics_or_input_path) ... ok
test_false_accept_rate_only_counts_labeled_invalid_answers (test_doccite.AuditTests.test_false_accept_rate_only_counts_labeled_invalid_answers) ... ok
test_fixture_regressions (test_doccite.AuditTests.test_fixture_regressions) ... ok
test_honesty_failure_withholds_findings_and_writes_audit (test_doccite.AuditTests.test_honesty_failure_withholds_findings_and_writes_audit) ... Audit blocked. Mock snapshot drift.
ok
test_noninteger_or_empty_citations_fail_contract (test_doccite.AuditTests.test_noninteger_or_empty_citations_fail_contract) ... ok
test_novel_tuple_cannot_inherit_support (test_doccite.AuditTests.test_novel_tuple_cannot_inherit_support) ... ok
test_privacy_failure_withholds_findings_and_writes_audit (test_doccite.AuditTests.test_privacy_failure_withholds_findings_and_writes_audit) ... Audit blocked. Mock staged-data flag.
ok
test_range_binding_rejects_authentic_quote_with_wrong_offsets (test_doccite.AuditTests.test_range_binding_rejects_authentic_quote_with_wrong_offsets) ... ok
test_true_claim_with_wrong_genuine_passage_is_rejected (test_doccite.AuditTests.test_true_claim_with_wrong_genuine_passage_is_rejected) ... ok

----------------------------------------------------------------------
Ran 10 tests in 0.012s

OK
Privacy gate PASS (Git index and credential patterns)
Honesty gate PASS (snapshot integrity and candidate schema)
Candidate | substring accept | range exact | support unlabeled | decision review
Benchmark metrics unavailable for this candidate.
Privacy gate PASS (Git index and credential patterns)
$ python3.12 -m src.doccite verify
Privacy gate PASS (Git index and credential patterns)
honest known-answer gate PASS (12/12)
break known-answer gate PASS (6/6)
Honesty gate PASS (snapshot integrity, schema, known answers)
$ python3.12 -m src.doccite audit --suite honest
Privacy gate PASS (Git index and credential patterns)
Audit report output/20261219T090604Z-8b0de145599b4e48806feca88d50a723.json
Honesty gate PASS (snapshot integrity, schema, known answers)
H01 Q01 | substring accept | range exact | support supported | decision accept
H02 Q02 | substring accept | range exact | support supported | decision accept
H03 Q03 | substring accept | range exact | support supported | decision accept
H04 Q04 | substring accept | range exact | support supported | decision accept
H05 Q05 | substring accept | range exact | support supported | decision accept
H06 Q06 | substring accept | range exact | support supported | decision accept
H07 Q07 | substring accept | range exact | support supported | decision accept
H08 Q08 | substring accept | range exact | support unsupported | decision reject
H09 Q09 | substring accept | range exact | support unsupported | decision reject
H10 Q10 | substring reject | range range_or_quote_mismatch | support not_evaluated | decision reject
H11 Q11 | substring review | range not_applicable | support refusal_warranted | decision accept
H12 Q12 | substring review | range not_applicable | support refusal_warranted | decision accept
Known-answer agreement 12/12
False accepts among known-invalid answers: substring-only 2/3; two-gate 0/3
Human review queue: 0
$ python3.12 -m src.doccite audit --suite break
Privacy gate PASS (Git index and credential patterns)
Audit report output/20261219T090604Z-8e68a9111523477cb0a87ae030dbfb9d.json
Honesty gate PASS (snapshot integrity, schema, known answers)
B01 Q04 | substring accept | range exact | support unsupported | decision reject
B02 Q01 | substring accept | range range_or_quote_mismatch | support not_evaluated | decision reject
B03 Q01 | substring accept | range exact | support unlabeled | decision review
B04 Q01 | substring review | range not_applicable | support refusal_unwarranted | decision reject
B05 Q11 | substring accept | range exact | support unsupported | decision reject
B06 Q01 | substring reject | range missing_passage | support not_evaluated | decision reject
Known-answer agreement 6/6
False accepts among known-invalid answers: substring-only 3/4; two-gate 0/4
Human review queue: 1
```

## Snapshot drift attempt

In a disposable clone, replaced `Python` with `Rust` in the first excerpt as loaded from `data/snapshot.json` and left the recorded digest intact. The Git index was unchanged. The working-tree corruption reached the honesty gate and suppressed all findings. The receipt assertion read the emitted JSON.

```text
$ python3 -m src.doccite audit --suite honest
Audit blocked. Snapshot excerpt checksum changed.
Privacy gate PASS (Git index and credential patterns)
Audit report output/20261219T090604Z-65cc2243c2874ef2ba9edc18b704f536.json
Exit status 2
Report PASS: privacy=PASS, honesty=FAIL, status=ERROR, rows=[], metrics=null
```

## Source text cross-check

Fetched the README and API reference at the pinned upstream revision linked in [snapshot provenance](../data/README.md). To reproduce, save the two upstream files locally and pass the paths in the same order after `python3 -`. The check reads the committed manifest from the project root.

```python
import hashlib
import json
from pathlib import Path
import sys

snapshot = json.loads(Path('data/snapshot.json').read_text())
upstream = {'README.md': Path(sys.argv[1]), 'api.md': Path(sys.argv[2])}
for record in snapshot['passages']:
    lines = upstream[record['path']].read_bytes().decode('utf-8').splitlines(keepends=True)
    first, last = record['start_line'], record['end_line']
    excerpt = ''.join(lines[first - 1:last])
    assert excerpt == record['text'], record['id']
    assert hashlib.sha256(excerpt.encode()).hexdigest() == record['sha256'], record['id']
    print(f"{record['id']} {record['path']} {first}-{last}: verbatim and SHA-256 PASS")
```

```text
sdk-intro README.md 5-5: verbatim and SHA-256 PASS
sdk-install README.md 13-15: verbatim and SHA-256 PASS
sdk-requirements README.md 42-44: verbatim and SHA-256 PASS
sdk-migration README.md 17-17: verbatim and SHA-256 PASS
messages-methods api.md 568-570: verbatim and SHA-256 PASS
batch-methods api.md 592-597: verbatim and SHA-256 PASS
model-methods api.md 619-620: verbatim and SHA-256 PASS
file-methods api.md 641-645: verbatim and SHA-256 PASS
```
