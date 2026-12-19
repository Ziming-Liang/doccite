# DocCite development log

## 2026-12-19 — Resolve the pitch's runtime dependency

- **Date:** 2026-12-19.
- **What I tried and expected:** The October pitch proposed testing documentation Q&A against Anthropic's native Messages API Citations. The final project's clean-machine run must work without model credentials.
- **What happened:** The pitch folder contains a comparison and video, while the implementation and evaluation were still proposed. Native Messages API calls introduce a credential dependency for the pitched path.
- **What I did next:** Keep the citation-faithfulness audit as the project. Evaluate recorded synthetic Q&A against a pinned public Anthropic reference. Preserve the separate text-location and claim-support decisions. Refer unfamiliar claims to a reviewer.
- **Human and AI contributions:** The student supplied the pitch and commissioned agent implementation. Codex chose the narrower runtime contract and delegated implementation to one Codex agent. Agent-generated evidence is identified as such. The student owns the final review and attestation.
- **What remains uncertain:** An offline evaluation can expose failure modes and verify the audit's behavior. It leaves the live service's current error rate and agreement between human reviewers unmeasured.
- **Evidence:** [Pinned source and annotation protocol](data/).

## 2026-12-19 — Secure a reproducible audit path

- **Date:** 2026-12-19.
- **What I tried and expected:** Fetch the instructor's Frictional repository and run the static audit locally. Locate the student's course checkout from the desktop pitch.
- **What happened:** The sandboxed Git fetch failed on GitHub DNS. The desktop `fall-2026` folder has the pitch but no Git metadata. Docker and Podman were absent from the command path.
- **What I did next:** The retried read-only clone fetched Frictional. A fresh local Git repository preserves implementation history and serves as the project handoff. The clean-machine commands use standard-library Python, and a Frictional run specification supplies the same commands to a reviewer with a container engine.
- **Human and AI contributions:** Codex performed the environment checks and selected the reproducibility path.
- **What remains uncertain:** Course repository access and a container execution receipt still need confirmation.
- **Evidence:** Frictional revision `ad1df6f110f1aa4a0853dd769cd9fefd281c1be4`, and the DocCite baseline commit `d28c06e`.

## 2026-12-19 — Trace a valid citation to the wrong method

- **Date:** 2026-12-19.
- **What I tried and expected:** Preserve the claim about token counting and replace its citation with a verbatim excerpt about message creation. Check whether both audit checks distinguish the two methods.
- **What happened:** The substring and exact-range checks passed for `B01`. The support check rejected the claim-passage pair. A new paraphrase in `B03` reached review, and changing a source excerpt caused the honesty gate to withhold every finding.
- **What I did next:** Compare the two rules over the same labeled invalid answers. Compare every snapshot excerpt and its digest with the pinned upstream lines. Add the raw terminal run and the independent source-check recipe to the handoff.
- **Human and AI contributions:** The build agent authored the fixture and implemented the audit. Codex ran the independent source comparison and deliberate snapshot corruption. Semantic labels remain Codex-authored pending human review.
- **What remains uncertain:** The two gates can constrain the known decision path. The run leaves coverage of new claims and live model behavior unmeasured.
- **Evidence:** [Honest run and deliberate breaks](reports/honest-run.md), [source provenance](data/README.md), and implementation commits `8b44e6a` and `d7d24f3`.

## 2026-12-19 — Respond to the first Frictional audit

- **Date:** 2026-12-19.
- **What I tried and expected:** Audit a clean clone of `947017b` with the instructor's CLI and follow its fix list.
- **What happened:** Frictional reported two P2 next steps: add a root license notice and give the README an explicit Install section. It identified a separate container phase that had not been requested.
- **What I did next:** Add the root rights and attribution notice. Document dependency checks and the temporary Git index required when Frictional copies a tree without its history. Add a `frictional-run.json` with network disabled during project execution.
- **Human and AI contributions:** Codex read the tool's report and made the licensing and execution documentation decisions. The build agent updated the README.
- **What remains uncertain:** The static tool inventories evidence. Grade and release decisions remain with the human reviewer. Container execution needs Docker or Podman.
- **Evidence:** [Install](README.md#install), [license notice](LICENSE), and [run specification](frictional-run.json).
