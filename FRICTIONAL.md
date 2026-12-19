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
