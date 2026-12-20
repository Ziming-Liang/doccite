# DocCite · Auditing citation faithfulness in documentation Q&A

**Demo:** [Explainer video, 3:24, with an uncut live terminal run](https://drive.google.com/file/d/14YGpbyfiUpmepj_cmabbCKOkUPiHrzRh/view?usp=drive_link) · [Pull request #1](https://github.com/Ziming-Liang/doccite/pull/1) · [Repository](https://github.com/Ziming-Liang/doccite) · [Runnable break](#try-it-in-one-minute)

## The problem

Picture an application engineer about to ship an assistant that answers developer questions from an SDK reference. Every answer carries a citation, and the review team spot-checks them by clicking the link and confirming that the quoted words exist. That check passes far more often than it should. A quote can be genuine, sit at a real location in the docs, and still describe a different method than the one the answer recommends. A developer who follows that answer writes the wrong call, and the citation made it look trustworthy.

The gap is between *the text exists* and *the text supports this claim*. Quote-presence checks are cheap and common. They measure the first property and are routinely read as evidence of the second. DocCite separates the two and makes each one a decision a reviewer can trace.

## What I built

DocCite is a standard-library Python CLI. It audits cited answers against a frozen snapshot of the public Anthropic Python SDK documentation, pinned to upstream revision `bf66a99`. It makes no model calls and needs no API key or network access when it runs.

```mermaid
flowchart LR
    C["Candidate answer<br/>question · claim · citation<br/>passage, start, end, quote"] --> PG
    subgraph Gates["Gates · a failure stops the run, exit 2, no findings"]
        PG["Privacy gate<br/>Git index: paths, binaries,<br/>non-UTF-8, credential patterns"] --> HG["Honesty gate<br/>excerpt SHA-256, schema,<br/>known-answer fixtures"]
    end
    HG --> M
    S[("Snapshot<br/>8 pinned excerpts<br/>line ranges + SHA-256")] --> M
    M{"Mechanical check<br/>quote exactly at<br/>start:end?"} -- no --> R1["reject<br/>support not evaluated"]
    M -- yes --> L{"Support ledger<br/>exact match on question,<br/>claim and citation?"}
    SL[("Support ledger<br/>14 labeled tuples<br/>with rationale")] --> L
    L -- supported --> A["accept"]
    L -- unsupported --> R2["reject"]
    L -- no entry --> V["review<br/>human queue"]
    A & R1 & R2 & V --> O["JSON audit in output/<br/>+ RUN_LOG.md entry<br/>source URL at pinned revision"]
```

The design comes down to three choices.

- **Bind the quote to its exact range.** The mechanical check requires the quoted text to sit at the declared zero-based character offsets. Appearing somewhere in the passage is not enough, so a pointer that is off by one character fails even when the words are authentic.
- **Look support up by exact key instead of asking a model.** A reviewed judgment exists for each exact combination of question, claim and citation, and carries a written rationale. An exact match decides accept or reject. Anything new, including a reasonable paraphrase, goes to a human instead of being guessed.
- **Gate every run.** If the Git index holds a prohibited file, an excerpt no longer matches its recorded digest, or the fixtures disagree with their declared outcomes, the run writes a blocked audit and exits with status 2. It prints no findings that could be mistaken for results.

The comparison baseline is the common practice: accept a citation if its quote appears anywhere in the named passage. Both rules run on the same candidates, so their counts share a denominator.

## The measurable improvement

These numbers come from `python3 -m src.doccite audit --suite honest` and `--suite break`, re-run in a fresh clone on 2026-12-20 with Python 3.12.16.

| Fixed suite | Known-invalid answers | Accepted by quote-presence baseline | Accepted by DocCite |
| --- | ---: | ---: | ---: |
| Honest | 3 | **2/3** | **0/3** |
| Deliberate break | 4 | **3/4** | **0/4** |

In the honest suite DocCite also accepted all seven supported answers and both warranted refusals, so it did not get to zero by rejecting everything. Its decisions matched the stored expectations in 12/12 honest cases and 6/6 break cases, and all 10 regression tests passed.

These counts describe two small authored suites, nothing more. They are evidence that the rules behave as specified on known cases. They are not an accuracy estimate for a live assistant.

## The break that shows why it matters

`B01` keeps a correct claim: *"Use client.messages.count_tokens."* Its citation points at the line just above the right one in the API reference, which documents `client.messages.create`. The quote is verbatim, and its offsets are exact.

```text
B01 Q04 | substring accept | range exact | support unsupported | decision reject
```

The baseline accepts it, because every word is really there. DocCite rejects it, because the support ledger records that this line names `create` and says nothing about counting tokens. This is the failure the project targets: a citation that survives a click-through check and still misleads.

The other breaks each probe one rule:

- `B02` keeps the authentic quote and shifts its range by one character. The baseline accepts it. The range check rejects it before support is consulted.
- `B05` attaches a genuine files-API line to a fabricated 90-day retention guarantee. The baseline accepts it. The ledger marks it unsupported.
- `B06` cites a passage ID that does not exist, and both rules reject it.
- `B04` refuses a question the docs do answer, and DocCite rejects the refusal.
- `B03` paraphrases the install instruction correctly. The pair has no ledger entry, so DocCite sends it to review rather than guessing.

I also corrupted one excerpt in a disposable clone, changing "Python" to "Rust" while leaving the recorded digest unchanged. The honesty gate blocked the run, exited with status 2 and returned an empty findings list. [Full terminal transcript](../reports/honest-run.md)

## Verified vs. inferred

| What DocCite reports | How far it can be trusted |
| --- | --- |
| Excerpt text, line range, upstream revision | **Verified.** Each excerpt was compared with the pinned upstream file and its SHA-256 recorded. The gate re-checks the digest on every run. |
| Quote-at-range result, baseline result | **Verified by script.** Pure string and offset comparison in `mechanical()`. |
| Support label and rationale | **Judgment.** Labels were drafted with an AI assistant and are kept open to human review. They are not computed from the text. |
| accept / reject / review, fixture agreement, false-accept counts | **Script output over the judgments above.** Agreement shows the code matches the fixtures' declared expectations. |
| Accuracy on new claims, reviewer agreement, live-model behavior | **Not measured.** |

The field-by-field version is in the [verified-data attestation](attestation.md).

## Failure modes

- **Source drift.** Upstream docs change after the snapshot was taken. A changed excerpt blocks the run, but an intact excerpt can still be outdated, and only a person comparing it with current docs will notice.
- **Contract violation.** Unknown fields, duplicate keys, empty quotes or non-integer offsets fail validation instead of being scored.
- **Authentic but irrelevant quote.** The B01 pattern. It is caught only when the ledger has a judgment for that exact pair.
- **Missing semantic coverage.** A correct paraphrase lands in review. This is safe, but it costs reviewer time and grows with answer variety.
- **Privacy scan limits.** Pattern matching cannot prove that no personal data exists. The Git-index scan looks for credential patterns, not names or emails; the email check applies only to candidate files. It does not inspect earlier commits.

## The one limitation it cannot verify

DocCite cannot decide on its own whether a passage entails a claim it has never seen. Everything it accepts or rejects on semantic grounds traces back to a stored judgment. A new claim gets a "review", never a verdict. That is the deliberate boundary. Closing it would take either a human labeler or a model judge, and a model judge would need its own validation against human labels before its verdicts could be trusted.

## Try it in one minute

You need Python 3.10+ and Git. No install step, no key, no network.

```bash
git clone https://github.com/Ziming-Liang/doccite.git
cd doccite
git checkout contrib/ziming-l-doccite
python3 -m src.doccite audit --suite break
```

Read the `B01` row for the wrong-method citation and the `B03` row for the human-review outcome. [Reproduction steps](../README.md) · [Candidate records](../data/break.json) · [Support ledger](../data/support.json)
