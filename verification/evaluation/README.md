# Controlled Agent and physical-device evaluation

Run in an authorized target project, not in this Skill checkout. Pin the same target baseline, prompt hash, model configuration, data, tool permissions, budget and capture states. Create independent worktrees and sessions for no-skill, pre-refactor skill, and current skill. For this refactor the pre-knowledge-first comparison revision is 7c29ca06e69ebcd43f1d674f4ea87fd3b2cb8640. Use actual selected current revision, not a floating branch. Repeat each arm at least twice per task; include at least two product modes for broader claims.

Capture the actual physical device, OS, browser build, display scale, input device, viewport, reduced motion setting, interactions and matched before/after screenshots. Headless Chromium, emulation or synthetic studies are useful but not physical-device evidence. Record cold/warm conditions, actual elapsed time, tokens (or explicitly unavailable), tool calls, workflow step evidence, bypasses and functional regressions. Keep raw private captures and transcripts outside the Skill repository. Review anonymized screenshots in randomized order by a reviewer not authoring the run. Record per-dimension ratings with evidence and separately reject hard functional/accessibility blockers.

The protocol template is [experiment.template.json](experiment.template.json). Run `python3 verification/evaluation/validate_experiment.py REPORT.json`. This validates report structure only. It cannot establish actual physical-device access, independent sessions, transcript truth or aesthetic quality. Do not publish claims until reviewers confirm provenance. A missing run, device, metric or independent review remains INCOMPLETE. No target-project changes are merged without explicit approval.

## Local experiment runner

Copy `runner-config.template.json` to a private workspace and configure actual local repositories, immutable revisions, prompt and explicit adapter argv. No credentials belong in the config. The adapter must start an independent Agent session, disable global/inherited skills, expose only the selected pinned Skill, and use the same model and permissions in every arm. The no-skill arm must not receive the Skill. If the host cannot isolate those inputs, the experiment remains incomplete.

```sh
python3 verification/evaluation/run_experiment.py prepare CONFIG.json /absolute/private/experiment
python3 verification/evaluation/run_experiment.py run /absolute/private/experiment no-skill-1
```

Follow the randomized manifest order; run each prepared ID once. Each trial has a detached target worktree, separate Skill worktree (except no-skill), context directory, stdout/stderr, elapsed time and binary source diff with hashes. The same prompt bytes are delivered through stdin. An explicit local adapter is necessary; the runner does not install or authenticate an Agent. Codex-style JSONL metrics are extracted when present; absent metrics remain unavailable. Review the actual session provenance; the directory ID alone is not independent-session evidence. Build and capture matching routes before and after each run, using the same physical device conditions. The manifest remains INCOMPLETE until independently reviewed; it is not the final evaluation report. Retain and later remove worktrees deliberately with git worktree remove, never delete the user's baseline or private output automatically.

For recorded experiments, use `--evidence-root PRIVATE_DIR --write-manifest REPORT_WITH_HASHES.json` to bind the actual source diff, transcript, before/after captures, interaction/build/workflow evidence files. Then run the validator on the hashed report with the same evidence root. A changed, missing, empty or external file fails. The summary uses medians and observed counts per arm; unavailable metrics are not converted to zero. Hashes do not certify physical-device provenance or independent reviewer judgment.
