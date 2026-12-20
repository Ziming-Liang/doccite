# Snapshot and benchmark records

The snapshot contains verbatim English excerpts from the Anthropic SDK for Python's README and generated API method reference. DocCite selected the passages and wrapped them in JSON with source locations and digests. Copyright 2023 Anthropic, PBC. The excerpts are distributed under the [upstream Apache 2.0 license](LICENSE-Anthropic.txt).

The source was retrieved on 2026-12-19 from the upstream revision pinned below. Excerpt line ranges are one-based and inclusive. Citation ranges are zero-based Unicode code-point offsets into the excerpt, with exclusive end offsets. SHA-256 is calculated on the excerpt's UTF-8 text, including its final newline. Codex authored the benchmark labels, scoped to the selected passages. The student reviewed the labels against the pinned source on 2026-12-20 before signing the attestation.

- [Upstream README](https://github.com/anthropics/anthropic-sdk-python/blob/bf66a99f6773d0df1946f966f28df46e65737af8/README.md)
- [Upstream API method reference](https://github.com/anthropics/anthropic-sdk-python/blob/bf66a99f6773d0df1946f966f28df46e65737af8/api.md)
- `questions.json` records questions, intended reference answers or refusals, precise references, and rationales.
- `support.json` records authored support judgments for exact question, claim, and citation tuples.
- `honest.json` contains hand-authored answers and refusals, including deliberate negatives.
- `break.json` contains adversarial mutations with expected outcomes. These fixtures establish local behavior and carry no claim about model quality.
