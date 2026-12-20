# DocCite development log

I led DocCite from my October pitch into the final project and delegated implementation and verification tasks to an AI agent. The log records the question I brought to the project, what I commissioned, the results of that work, and my review and signature of the evidence. [Contribution record](CONTRIBUTIONS.md)

## 2026-12-19 — Resolve the pitch's runtime dependency

- **Date:** 2026-12-19.
- **What I tried and expected:** In my October pitch, I proposed testing documentation Q&A against Anthropic's native Messages API Citations. The final project's clean-machine run must work without model credentials.
- **What happened:** The pitch folder contains a comparison and video, while the implementation and evaluation were still proposed. Native Messages API calls introduce a credential dependency for the pitched path.
- **What I did next:** I asked an agent to take the pitch through the final build. Its implementation keeps the text-location and claim-support checks, evaluates synthetic Q&A against a pinned public reference, and routes unfamiliar claims to a reviewer.
- **Human and AI contributions:** I framed the citation-faithfulness question in my pitch and brought the earlier comparison into the final project. I commissioned the implementation. The agent narrowed the runtime requirements and built the offline evaluation. I am responsible for reviewing and signing the final evidence.
- **What remains uncertain:** An offline evaluation can expose failure modes and verify the audit's behavior. It leaves the live service's current error rate and agreement between human reviewers unmeasured.
- **Evidence:** [Pinned source and annotation protocol](data/).

## 2026-12-19 — Secure a reproducible audit path

- **Date:** 2026-12-19.
- **What was tried and expected:** My project needed a reproducible audit and a copy of the implementation history for handoff. As part of the work I delegated, the agent tried to fetch the instructor's Frictional repository, run the static audit locally, and locate the course checkout from my desktop pitch.
- **What happened:** The sandboxed Git fetch failed on GitHub DNS. The desktop `fall-2026` folder has the pitch but no Git metadata. Docker and Podman were absent from the command path.
- **What the agent did next:** The agent retried the read-only clone and fetched Frictional. It set up a local Git repository for the build history and documented standard-library Python commands for a clean machine. The run specification supplies those commands to a reviewer with a container engine.
- **Human and AI contributions:** The agent checked the environment and chose the reproduction commands.
- **What remains uncertain:** Course repository access and a container execution receipt still need confirmation.
- **Evidence:** Frictional revision `ad1df6f110f1aa4a0853dd769cd9fefd281c1be4`, and the DocCite baseline commit `d28c06e`.

## 2026-12-19 — Trace a valid citation to the wrong method

- **Date:** 2026-12-19.
- **What was tried and expected:** My pitch asked whether a real citation actually supports the answer. The agent tested that question by keeping a claim about token counting and replacing its citation with a verbatim excerpt about message creation.
- **What happened:** The substring and exact-range checks passed for `B01`. The support check rejected the claim-passage pair. A new paraphrase in `B03` reached review, and changing a source excerpt caused the honesty gate to withhold every finding.
- **What the agent did next:** The agent compared the two rules over the same labeled invalid answers and checked every excerpt and digest against the pinned upstream lines. It added the terminal transcript and source-check instructions to the handoff.
- **Human and AI contributions:** The distinction between a genuine quote and a supporting quote came from my pitch. The agents turned it into benchmark cases, implemented the checks, compared sources, and deliberately corrupted a snapshot to test the failure path. I reviewed the support labels on 2026-12-20; see the last entry.
- **What remains uncertain:** The two gates can constrain the known decision path. The run leaves coverage of new claims and live model behavior unmeasured.
- **Evidence:** [Honest run and deliberate breaks](reports/honest-run.md), [source provenance](data/README.md), and implementation commits `8b44e6a` and `d7d24f3`.

## 2026-12-19 — Respond to the first Frictional audit

- **Date:** 2026-12-19.
- **What was tried and expected:** The agent audited a clean clone of `947017b` with the instructor's CLI and checked its fix list.
- **What happened:** Frictional reported two P2 next steps: add a root license notice and give the README an explicit Install section. It identified a separate container phase that had not been requested.
- **What the agents did next:** The agents added the rights and attribution notice and documented the dependency checks and temporary Git index. They added `frictional-run.json` with networking disabled during project execution.
- **Human and AI contributions:** The agents interpreted the audit and revised the license notice, README, and run specification.
- **What remains uncertain:** The static tool inventories evidence. Grade and release decisions remain with the human reviewer. Container execution needs Docker or Podman.
- **Evidence:** [Install](README.md#install), [license notice](LICENSE), and [run specification](frictional-run.json).

## 2026-12-20 — Review the support labels and sign the attestation

- **Date:** 2026-12-20.
- **What I tried and expected:** Before signing, I checked the 14 judgments in `data/support.json` and compared B01 with the pinned upstream `api.md`, lines 568 and 570.
- **What happened:** Line 568 names `client.messages.create`, so B01's exact quote does not support the token-counting claim. Line 570, which H04 cites, does. I kept all 14 labels unchanged.
- **What I did next:** I signed the attestation for commit `54b39cb`.
- **Human and AI contributions:** The labels were drafted by the AI agent. The review and the signature are mine.
- **What remains uncertain:** One reviewer checked the labels, so agreement between reviewers is still unmeasured, and new paraphrases still need a human judgment.
- **Evidence:** [Signed attestation](docs/attestation.md), [support ledger](data/support.json), commit `c14e28d`.
