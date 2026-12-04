# Real-project benchmark — measure outcomes, not gate counts

## Objective
Evaluate whether invoking the Skill improves a real existing frontend. Repository unit tests, synthetic HTML examples and static checks remain useful regressions but are not a benchmark of agent design capability.

## Reproducible experiment
1. Choose a real authorized project and a concrete route with actual code, dependencies and workflows. Keep project identifiers, URLs, data and screenshots in the target project or a private evaluation workspace, not reusable Skill rules. Pin baseline commit, Skill revision, model/configuration, task prompt, viewport, theme, locale, fixture or real data, and time/tool budget.
2. Use independent clean worktrees or branches. Compare a no-Skill or previous-Skill run and current-Skill run with identical prompt and constraints. Do not feed the current run the expected repair or output of the comparison run. Record actual agent transcript/tool actions, source diff, build and runtime behavior. A maintainer-authored repair is a calibration run, not an independent Skill invocation.
3. Capture matched before/after screenshots on real app routes, including opened controls and responsive states. Run existing project build and real interaction tests. If the frontend uses intercepted fixture API responses, label this real frontend + fixture data, not backend E2E.
4. Independently review anonymized screenshots side by side in randomized order when practical. Rate hierarchy, composition, alignment, shape/spacing, typography, task clarity, component consistency, and visual craft from 0 (poor) to 4 (excellent), with concrete evidence per dimension. Require functional preservation and hard blockers (S0, collisions, unresolved native control drift, accessibility/behavior regressions) separately. Do not use the score alone as an aesthetic oracle.
5. Compare pass rates and improvements over repeated tasks and independent runs. Record failure stage (context, design decision, integration, implementation, iteration, verification). Fix the execution bottleneck, not another screenshot-specific rule. Use at least two distinct product modes before making broad claims.

## Result classes
- BASELINE: actual source/rendered state inspected.
- CALIBRATION: maintainer-authored real application change and measured outcome; not evidence of independent agent efficacy.
- INDEPENDENT_COMPARISON: controlled independent agent runs plus human/independent review and evidence.
- INCOMPLETE: missing actual app, independent run, screenshots, or applicable runtime test; name the limitation.

For a stronger controlled experiment use the [evaluation protocol](../../verification/evaluation/README.md), with paired real-device observations, distinct agent sessions, pinned revisions and measured token/tool/time use. Use the legacy template in laboratory/examples/real-project-benchmark.template.json for compatibility. The validator checks report completeness, not screenshot truth, actual independence or visual quality. It rejects declaring independent comparison without run provenance, matched captures, actual tests and reviewer evidence. Keep reports outside the Skill checkout unless synthetic and explicitly labeled. Do not merge experimental target-project changes into production without the user's approval.