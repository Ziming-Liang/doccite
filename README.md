# DocCite

DocCite audits whether citations in documentation Q&A resolve to the claimed text and whether that exact question, claim, and citation combination has documented support. It runs offline against a frozen snapshot of the Anthropic Python SDK reference and routes unreviewed combinations to human review.

## Install

Use Python 3.10+ and Git on Linux or macOS. Clone the repository and check the prerequisites from its root.

```bash
python3 --version
git --version
```

The project uses the Python standard library and requires no package installation, model sign-in, network access during execution, or API key. In the Frictional container only, the tool copies the source without `.git`. Initialize a temporary index there for the privacy gate with `git init -q && git add -A`.

## Run and verify

```bash
python3 -m unittest discover -s tests -v
python3 -m src.doccite verify
python3 -m src.doccite audit --suite honest
python3 -m src.doccite audit --suite break
```

The first two commands run regression tests and verify the staged Git index, snapshot structure, excerpt checksums, and known-answer fixtures. Each audit prints a per-case table and writes a JSON report to `output/` and an entry to [RUN_LOG.md](RUN_LOG.md). A blocked run exits with status 2 and records the failed gate with no findings.

To audit a public or synthetic response from another system, save a single object using the `candidate` shape in [the break fixtures](data/break.json) and run `python3 -m src.doccite audit --candidate /path/to/public.json`. The report preserves the response and evidence, so use only content you can share. The input path is omitted and benchmark metrics are left blank. New claim-citation combinations go to review.

## Why believe the output?

The [questions](data/questions.json) contain expected answers or refusals, a source range where applicable, and a rationale. The [support ledger](data/support.json) records Codex-authored judgments of whether the verbatim source supports a precise claim for its question. The student reviewed these judgments before signing the attestation. The [honest fixture](data/honest.json) and [break fixture](data/break.json) carry expected decisions that the program checks before displaying an audit. Every mechanically resolvable answer records the pinned upstream source and excerpt checksum.

On the authored honest fixture, the audit matched all 12 expected outcomes. Among the fixture's three labeled invalid answers, substring-only accepted two and the two-gate audit accepted zero. The audit accepted seven supported answers and two warranted refusals. The deliberate break fixture matched all six expected outcomes, including a correctly stated claim paired with a real but unrelated method-reference quote, a valid quote with a wrong range, and a paraphrase routed to review. Reproduce these counts with the two audit commands above.

The comparison uses the same candidates for both decision rules. Substring-only checks whether the quote appears in the named excerpt. The two-gate rule additionally binds the exact declared offsets and requires an authored support label. The numbers describe this fixture, where the cases and labels were designed together. The evaluation provides no estimate of accuracy on fresh answers or model output.

## Design decisions

- Freeze the licensed SDK method reference and selected README passages at a Git revision. The manifest includes source lines and excerpt checksums, so a reviewer can inspect the exact evidence after upstream docs change. [Snapshot provenance](data/README.md)
- Use unmodified offsets and preserve the original quote. A pointer to the wrong range fails the mechanical gate even when that quote appears elsewhere in the excerpt.
- Use exact support tuples instead of a model judge. The labels expose the reasoning for reviewed cases and preserve human review for novel wording or new questions.
- Use authored candidate responses for the submitted run. The pitch proposed live native Citations, and the final implementation preserves the citation audit with a dependency-free benchmark and no model calls. [Decisions and process log](FRICTIONAL.md)

## Handoff

[AI instructions](recipes/AGENTS.md) · [Human card](recipes/doccite.card.md) · [Verified-data attestation](docs/attestation.md) · [Portfolio case study](docs/portfolio.md) · [Run history](RUN_LOG.md)
