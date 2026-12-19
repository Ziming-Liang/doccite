# DocCite · Auditing citation faithfulness in documentation Q&A

An engineer reviewing a documentation assistant needs to know whether the cited passage justifies the answer before shipping the feature. A genuine quote can come from a neighboring method and still leave the user's question unanswered. DocCite turns each citation into a decision a reviewer can trace to a source line or a support judgment.

## A citation has two checks

The CLI reads candidate answers against a pinned snapshot of the Anthropic Python SDK reference. It first checks that the quoted text occupies the declared character range in the named excerpt. Then it looks for a recorded judgment on the exact combination of question, claim and citation. A reviewed, supporting passage can pass. A broken pointer or an unsupported claim is rejected. A new combination with a valid pointer goes to a reviewer.

The resulting JSON records the original candidate, the decision at each check, the source link at its pinned revision, and the support rationale when one exists. This lets a maintainer see which source to open and which judgment to revisit after an update.

## What the benchmark caught

On the twelve authored cases in the honest suite, searching for the quote anywhere in its named passage accepted **2 of 3 known-invalid answers**. Requiring a matching range and recorded support accepted **0 of those 3**. The same run accepted seven supported answers and two warranted refusals. The comparison uses the same candidates and denominator for both rules.

The deliberate break used a valid excerpt about `client.messages.create` as evidence for a claim about `client.messages.count_tokens`. The quote and its range resolved exactly. The support record flagged the mismatch and the audit rejected it. A plausible paraphrase with an exact citation went to review because its wording was absent from the support ledger. [Terminal evidence and case trace](../reports/honest-run.md)

## What a reviewer can verify

Text, offsets and source revision are inspectable. Support is a documented interpretation, and the benchmark's agreement measures behavior on the authored cases. The benchmark leaves the live assistant's error rate and generalization to unseen answers unmeasured.

- **Source drift.** A changed snapshot can make a stored citation stale. The pinned revision identifies which text the audit actually used.
- **Contract violation.** Malformed candidates or wrong offsets block a finding or reject the citation, depending on the violated rule.
- **Valid but irrelevant quotes.** A correct pointer can lead to a different method. The support check needs a claim-specific rationale.
- **Missing semantic coverage.** Novel wording can require review even when it is correct. The audit cannot independently decide entailment on a new claim.

## Try the break

From a checkout with Python and Git, run:

```bash
python3 -m src.doccite audit --suite break
```

Read `B01` for the unrelated method and `B03` for the human-review outcome. [Reproduction steps](../README.md) · [Candidate records](../data/break.json)
