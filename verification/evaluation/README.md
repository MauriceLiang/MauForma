# MauForma evaluation

Repository regression checks establish the behavior of the Skill and its examples. Actual application acceptance concerns the product in the current coding agent's authorized workspace. Controlled effectiveness studies are separate, optional maintenance work.

## Engineering regression

For a local retrieval comparison, run `python3 verification/evaluation/benchmark_retrieval.py --skill-root /path/to/checkout` for each revision. Use the same copy of the benchmark and [query set](retrieval-cases.json) for both. The benchmark measures guide rank, component eligibility and local query time. Use `--cases` with the [bilingual challenge set](retrieval-challenge.json) or the [additional queries](retrieval-generalization.json) to exercise multi-intent requests and deployment constraints. Label each intent with a separate group of guide IDs. A compound query scores a hit when the top three distinct guides cover every labeled group. Resource cases check explicit framework and permission constraints where supplied. The output separates graph compilation from median and nearest-rank p95 latency on one compiled graph. These small sets serve as regression measurements.

To compare an optional [offline index](../../core/WORKFLOW.md#automatic-retrieval), add `--semantic-index DIRECTORY`. Record its revision, model runtime, case hash and index startup time separately. Freeze the candidate and independently labeled requests before scoring. Keep automatic runs free of supplied decisions and intent rewrites. Retain empty groups in the main score and report their effect on the attainable ceiling.

Run again with `--focus` to score the actual compact suggestions, including the compatibility filter and three-guide budget. Compare like modes and case hashes. The benchmark records each intent hit separately from whole-request success. An empty group cannot match and stays in the denominator. A single guide may satisfy multiple groups. Focus has no rank beyond three. Older versions may rebuild the index on each Focus call, so compare query times only with the same reuse behavior.

For an assisted Focus comparison, provide only the original requests and the output of `engine/mauforma.py decisions` to an independent reader. Keep labels and rankings hidden. Save a JSON object mapping each exact guide query to an ordered list of zero to three decision keys. Freeze it before scoring. Replay with `--focus --decisions FILE`. The report identifies this mode separately and hashes its input. Timings exclude reader judgment. Repeat in a new context with a different order to assess stability. Report both runs.

Freeze new prompts, guide labels and the candidate independently before the first comparison. Use the same dataset for both versions and keep regressions, incomplete labels and misses. Group by intent count and language when available. The 95% Wilson interval describes uncertainty under independent request sampling. Related intents are not independent trials. Synthetic cases and repeated development runs cannot establish field reliability.

Use `--strict` to make a missed guide or resource expectation fail the command. Push and PR checks run the three fixed sets and attach the per-query JSON under the `retrieval-results` artifact, including misses when the gate fails. The MRR uses the rank of the last matched intent for compound tasks and zero reciprocal rank for a missing intent.

The [expanded set](retrieval-expanded.json) adds 70 bilingual, multi-intent and compatibility queries. CI runs it in strict mode, requiring all 52 guide tasks and all 18 resource tasks to pass. For guide questions, a hit requires all labeled intents in the top three distinct guides. Use `--lexical-only` to disable semantic ranking and clause votes and `--diagnostic-depth 80` to inspect targets beyond the normal candidate window. The reports separate graph compilation, lexical index build and reused-index query time. For an independently authored private holdout, freeze the dataset and its SHA before running it against the pinned candidate. Use `--min-guide-hits-at-3` with the ceiling of 90% of the guide count. Resource expectations remain mandatory.

Run `python3 verification/evaluation/workflow_matrix.py` to inspect full-guide and section-level requirements, applicable rule sources, optional resources, upstream outputs and verification obligations. The matrix replays ten templates across four product modes using fixture artifacts and incomplete verification evidence. It checks alternative ready-node order, rewinding verification, source reads for a selected Glisse control and planning compatibility for every declared framework.

## Import actual application evidence

Apply [Browser QA](../../knowledge/guides/browser-qa-protocol.md) and the current workflow's verification obligations on the actual product. Use [the application template](application.template.json) to package evidence already collected during the task. It accepts a single review or implementation and does not require a controlled study.

- Record the task, authorized scope, pinned target baseline and actual Skill revision. A review includes the original work record. An implementation also includes the actual source diff. Use the `artifacts` map for these and other original files. Record the host or model in the task notes only when known.
- For each applicable check, record `PASS`, `FAIL`, `NOT_TESTED`, `BLOCKED` or `NOT_APPLICABLE`. Passed and failed checks cite a real file in `evidence`. The other statuses need a `reason`. Keep the actual workflow obligations and any target-device limitations intact.
- Use the `metrics` map for observed time, tool calls, tokens or rework, with a supporting file under `artifacts.metrics_evidence`. Omit unmeasured metrics or set them to `UNAVAILABLE`.
- Use `EVIDENCE_RECORDED` when the record is complete, even if some product checks failed. This status records the observations. Assess the product separately based on the actual checks. Use `INCOMPLETE` with blockers when the evidence record is unfinished.

For example, a single real check can be recorded as `"settings-save": {"status": "PASS", "evidence": "settings/save-integration.log"}`. An uncaptured native popup can be recorded as `"native-picker": {"status": "NOT_TESTED", "reason": "Target OS unavailable"}`. Neither form requires an experiment process or usage exports.

From the Skill root, bind the report to local file content and then verify it again.

```sh
python3 verification/evaluation/validate_experiment.py REPORT.json --evidence-root PRIVATE_DIR --write-manifest REPORT_WITH_HASHES.json
python3 verification/evaluation/validate_experiment.py REPORT_WITH_HASHES.json --evidence-root PRIVATE_DIR
```

Paths in the report resolve inside the evidence root. The validator rejects changed, missing, empty or external files, allowing an empty source diff where no source changed. It writes a new report without replacing the source report. A hash verifies bytes and file identity. Device provenance, independence, actual product behavior and review quality still require checking the underlying evidence. Keep raw captures and transcripts outside the Skill repository and use only authorized target projects.

## Controlled effectiveness study

Use [the study template](experiment.template.json) for explicit comparisons. Before running, freeze the same target baseline, original task prompt and its SHA-256, model and runtime configuration, data, tool permissions, stopping rules, capture states and measurement methods. Compare no Skill, the previous pinned revision and the current pinned revision across fresh sessions and independent clean workspaces. The no-Skill arm must not see MauForma. Use at least two runs per arm per task. The existing broad study protocol uses three representative tasks across at least two product modes, for at least 18 runs.

Preserve each original transcript, source diff, matched before/after captures, interaction and build records and workflow evidence. Record the physical device model, OS, browser build, display scale, input, viewport, reduced-motion setting and capture provenance. Match the conditions across arms. Preserve fixture and headless runs as engineering comparisons with their real scope. Arrange independent, blinded review of randomized, anonymized captures. Preserve evidence for the existing dimension scores and hard functional or accessibility blockers.

In schema 3, each run records the effective configuration, actual isolated-session and Skill-exposure evidence, and measurement records in `effective_config_evidence`, `session_evidence` and `metrics_evidence`. Use its actual session identifier and workspace, assigned `skill_revision`, boolean `mauforma_exposed` and `execution_result` (`COMPLETED` or `FAILED`). Retain failed runs and their functional result. An isolated directory alone does not establish isolated context. Confirm the absence of the Skill in the control arm and verify the actual pinned revisions in both treatment arms.

Use the same predefined `workflow_checks` for each arm and enter `workflow_observations` as `met`, `missed` or `unobserved`, with supporting locations in `workflow_evidence`. Record treatment-specific Skill use separately. A rework cycle is a round of changes following a failed check or review, followed by a recheck. The summary counts only fully observed runs for median adherence.

Declare each metric's common basis and whether it is required for the intended conclusions in `metric_protocol` before running. Record `UNAVAILABLE` for unavailable optional values. If a token claim requires measurements, mark tokens required and leave the study incomplete until comparable values exist for all runs. Do not mix incompatible cache accounting, timing or event definitions. Schema 3 withholds comparative medians for any metric with incomplete cohort coverage and reports denominators. Schema 1 and 2 reports retain their original requirements and are read without migration.

Use the same validator as above. Set `prompt` to the original prompt file path and `review.order_evidence` to the randomized review-order record so both can be bound to the study. A completed study needs the run, comparability, capture and review evidence. A missing required observation or insufficient ability to prove isolation means the study is incomplete. Ordinary Skill use and confirmed engineering checks can proceed independently. Publishing efficacy claims requires the actual study.

### Prepare an offline visual review

From the repository root, run `python3 verification/evaluation/blind_review.py pack study.json packet` with a new output directory. The tool uses each run's `id` and `after_capture` relative to the input JSON. For a sequence, use a separate manifest with the same IDs, neutral state labels and static PNG files in corresponding order. For example, this two-run rehearsal exercises the review process.

```json
{
  "states": ["Opened", "Adjusted", "Reset"],
  "runs": [
    {"id": "before", "captures": ["a/open.png", "a/edit.png", "a/reset.png"]},
    {"id": "after", "captures": ["b/open.png", "b/edit.png", "b/reset.png"]}
  ]
}
```

Keep data, scale, input and capture timing matched. Use sRGB screenshots, check each state for matching content and remove identifying details from the pixels and labels before packing. The tool checks corresponding pixel dimensions, strips PNG text and EXIF chunks and randomizes the run order once across states. Preserve original files. Check the generated page for decoding and color fidelity.

Give only `packet/review.html` and the neutral task to the reviewer. Keep `packet/order.json` private until ratings are returned. The self-contained viewer switches runs at the same state. Click a capture for actual size. Each dimension needs a score and observable evidence. Export before closing or refreshing. Observe interaction, accessibility and performance separately.

Run `python3 verification/evaluation/blind_review.py decode packet/order.json ratings.json` to map a completed ballot to `review.ratings`. Keep the ballot and use the private order file as `review.order_evidence`. Record reviewer identity and blinding from the actual process. The tool cannot certify either, infer treatment effects or complete a study. A two-version rehearsal with browser captures measures the particular implementation only.

### Optional external-command runner

You can complete and import either kind of evidence manually. The optional runner prepares worktrees and invokes only commands you explicitly select. Copy [the runner configuration](runner-config.template.json) to a private workspace, replace the command placeholder, pin the repos and revisions, and describe the real execution policy. The schema 2 runner uses the same argument array for every arm. Vary the Skill exposure via the assigned condition, not the model, permissions, stopping rule or prompt.

```sh
python3 verification/evaluation/run_experiment.py prepare CONFIG.json /absolute/private/experiment
python3 verification/evaluation/run_experiment.py run /absolute/private/experiment no-skill-1
```

Use randomized manifest order and execute trials serially. The runner passes the same prompt via stdin, executes directly in the trial worktree and provides `{worktree}`, `{skill}`, `{run_dir}`, `{prompt}` and `{arm}` placeholders. It also sets per-trial `MAUFORMA_EXPERIMENT_CONTEXT`, `MAUFORMA_EXPERIMENT_SKILL`, `MAUFORMA_EXPERIMENT_ARM` and, for schema 2 configuration, `MAUFORMA_EXPERIMENT_CONFIG_EVIDENCE`. These carry local trial information. The external command or researcher owns permissions, isolation and the actual session record.

The runner saves verbatim stdout and stderr, wall-clock time, execution failure status and the baseline-relative Git diff with hashes. It leaves usage unavailable and the trial manifest incomplete. Import the records into the study report and add the actual independent session, effective configuration, captured metrics and device/review evidence. Use distinct workspaces, preserve raw artifacts, and remove temporary Git worktrees deliberately when no longer needed. The former automatic Codex launcher is available in Git history for historical reproducibility. An [optional offline converter](optional/codex/convert_usage.py) reads historical Codex JSONL when explicitly invoked with its recorded exit code. Its output is measurement input to review against the original log. The report validator and the converter work entirely from existing local evidence.

To measure model variability, let independent readers use the same Skill and `decisions --outcomes` output with only the raw queries. Freeze their choices before scoring. Run `python3 verification/evaluation/decision_stability.py A.json B.json C.json --consensus majority.json` for first-choice agreement, exact unordered set agreement and mean pairwise Jaccard overlap. Empty pairs are excluded from overlap. Replay each file separately with `--focus --decisions FILE`. Report the range and cases passing all runs. Majority replay is an additional experiment with extra model cost. Ordinary use needs one reader.

### Source-bound outcomes

For an assisted run, let a fresh reader see only the Skill entrypoint, the output of `decisions --outcomes` and the original queries. Record each exact query as a JSON key with an ordered array of `[decision, quote]` pairs. Freeze this file before scoring. Run `benchmark_retrieval.py --cases CASES --focus --goals FILE` and keep each independent run. This measures reading choices with gap diagnostics. Compare the first three compatible guide IDs using the same rules as raw retrieval. Report goal review statuses separately. A located section or an unassigned text span alone cannot establish whether an outcome has been solved.

### Chapter selection

Keep the reader's catalog and original queries separate from independently recorded guide IDs and source lines. For each run, report whole requests covered by the first three compatible guides, then check the narrower question of whether each goal has supporting lines inside the selected non-root chapters. Count only `reader-selected` and `located` sections. Empty reference groups stay in the denominator. Compare the actual text in `--brief` separately because a source line can fall beyond the excerpt budget. Report unresolved goals and costs alongside hits. A reader's selection is never ground truth.

## Triage product feedback

Optional maintenance step for recorded applications. In the local report add a reviewer hypothesis to a failed check when the evidence supports it. Keep the reason, reproduction and private data in the authorized project. Use a minimal regression that distinguishes two plausible designs.

```json
{
  "status": "FAIL",
  "evidence": "checks/return.txt",
  "feedback": {
    "cause": "judgment",
    "reason": "The brief included return context but the chosen detail view discarded the working set.",
    "regression": "Filter to two results, open the second, return and verify selection, focus and scroll."
  }
}
```

Choose the earliest supported cause. Use `knowledge` for missing guidance, `retrieval` for absent relevant passages, `judgment` for a poor choice despite available guidance, `implementation` for divergence from the intended behavior, and `review` for an omitted acceptance check. Leave uncertain failures unclassified. A preference alone belongs in the project record.

Use the existing application validation and manifest step before aggregation. Supply reports that share an evidence root.

```sh
python3 verification/evaluation/triage.py --evidence-root "$EVIDENCE" "$REPORT_A" "$REPORT_B"
```

The command verifies recorded file hashes and groups observations by Skill revision and intent. It reports check counts and the observed sample size per metric. Missing measurements stay missing. It rejects duplicate task records, leaves unclassified failures visible, and emits no task text, screenshots or free-form reviewer notes. Reviewers must separately confirm the content and attribution of each finding. Compare like tasks under controlled conditions before attributing improvements to the Skill. Add a reusable case only after checking the opposite condition. Never promote a customer's preference automatically.
