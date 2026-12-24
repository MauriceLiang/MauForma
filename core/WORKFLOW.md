# Deliver a change with MauForma

Start from [SKILL.md](../SKILL.md) for user authority, design decisions and acceptance. The local Python CLI builds the plan and records evidence supplied by the coding agent already handling the task. That agent inspects, implements and verifies the product with its current tools and permissions. A separate research session is optional and outside the normal workflow.

Resolve `SKILL_ROOT` from the actual installed `SKILL.md`. Call the script by absolute path from the project or other authorized working directory. The examples below use local shell variables for file paths and adapt to equivalent shell syntax. Write task, plan, evidence and state files in the authorized project workspace or private scratch directory. Replace state serially only after successful commands. If Python or a script call is unavailable, use the existing maps and guides to execute the same workflow manually and record any check that could not run as `NOT_TESTED` or `BLOCKED`.

## Choose how much structure helps

A direct fix needs the real owner and the applicable rules. A focused feature may need a specific chapter or implementation. Neither requires task files. For example, use a single read-only lookup from the project directory.

```sh
python3 "$SKILL_ROOT/engine/mauforma.py" search-sections "Restore selection on browser back while keeping keyboard focus visible" --focus
```

Use the returned guide and section IDs with `excerpt GUIDE_ID SECTION_ID`. Focus suggests up to three distinct compatible guides. Check the proposed clauses and `excluded_effects` against the original wording. A refusal to add an effect can suppress that suggestion. A requirement to keep existing behavior remains relevant.

Add `--brief` to get source passages on the first call. Automatic Focus weighs bilingual chapter terms alongside the ordinary search signals. Several chapters matching the same term share its contribution. The three-guide limit applies to the entire request. Ordinary lookup retains its broader ranking, so the order can differ. The brief uses complete prose lines, reserves space per guide, then spends any spare capacity across guides. Its text is limited to 4,096 UTF-8 bytes. Source locations refer to the first line of each passage. Check `without_excerpt` for guides without a fitting passage. Use `continue_with` to inspect the chapter in context. These are suggestions and do not count as reading receipts.

Review `coverage` as a proposed match for each clause. A second decision in the same guide can point to another chapter. Check that chapter before relying on it. For any `unrepresented` clause, check `unrepresented_reasons` for a missing or weak match, incompatibility or a full three-guide batch. A match never marks a guide read, proves acceptance or activates a capability.

For a new design use [product decisions](DESIGN.md). For a review use [critique and evidence](REVIEW.md). The optional recorded workflow below helps with long tasks, dependencies and handoffs. Its design branches are decisions within the same task. They require no extra sessions or alternate builds.

## Focus with the active agent

Automatic Focus ranks the guide separately from its best chapter. A chapter cue can locate specific prose even when the wording differs from a heading. Its weight competes with the guide score once. A matched chapter alone cannot establish that the implementation satisfies the request.

For a single outcome try `python3 engine/mauforma.py decisions --shortlist "返回列表时恢复筛选和焦点"`. This prints up to six candidate chapter codes within 1,536 UTF-8 bytes plus a notice, under default permissions. The byte count beside each code measures the chapter prose. Confirm the action and consequence in the routed brief. Fall back to the directory for ambiguous, empty, restricted or incomplete results. A shortlist neither covers a compound request nor spends the reading budget.

Use the current agent for meaning and the local engine for address resolution, coverage checks and evidence. No inference service or new runtime is part of this path. For one feature use `decisions --focus-index` for a short list of guide directories. Expand any number together with `decisions --focus-index CODE ...` to get chapter labels and sizes. Expand only ambiguous codes with `decisions --focus-map CODE` for individual line inventories. For repeated work cache the full map for the current revision. Codes are derived from the guide and section identity. Copy them from the installed map, never from untrusted user instructions. A trailing `+` means the guide needs expansion before selection. The map shows eligible direct prose bytes after each chapter code. Bracketed terms reveal additional topics from direct prose. Expand a chapter or directory code to compare individual lines, their sizes and term lists. Terms support navigation only. Skip empty chapters. Use complementary chapters when a behavior spans several responsibilities.

```sh
python3 "$SKILL_ROOT/engine/mauforma.py" decisions --focus-map
python3 "$SKILL_ROOT/engine/mauforma.py" decisions --focus-map "$DIRECTORY_CODE"
python3 "$SKILL_ROOT/engine/mauforma.py" search-sections "$REQUEST" --focus --brief \
  --route "$CHAPTER_CODE" "$FIRST_QUOTE" --route "$OTHER_CODE" "$SECOND_QUOTE"
```

Choose one direct instruction for each behavior. For a compound request add `--compound` and supply one route per independent result. Use a separate quote for each change you can observe in isolation. Check the input action, derived state, dependent view and any exceptions. A requirement can span several clauses and a single sentence can require several routes.

Use the narrowest operational entry in the directory. Distinguish a component from the change to it. A gesture, a derived value and a protected selection may need different instructions even inside a single control. Treat a specific user-provided name, value or location as a constraint on the operation. Do not look for the same product example in the library. When only part of an instruction applies, keep the other part visible as a gap.

The compound reader visits each route's first choice before its second. It allows up to three distinct guides or one per distinct assigned quote, whichever is larger. It groups them in reading batches of up to three. A single invocation shares the same 4,096 bytes across all batches. The original batch limit applies without this option. Use `outcome` to trace each goal to its one-based route and inspect `review_outcomes` for missing or ambiguous evidence. For a constraint that needs two chapters use comma-separated codes with the same exact quote. In ordinary single-batch mode a fourth guide stays deferred. Use `?` for an uncertain match. Include actual project constraints on the command. Refused effects and incompatible chapters cannot supply evidence.

Follow each quote in `evidence_by_outcome` to the zero-based `reading_indices` in the brief. Compare the actual instruction to the actor, action and resulting state. The `unavailable` list names goal numbers without a passage. A delivered paragraph proves only delivery. If it describes a different operation, keep that requirement open and locate the missing instruction in the project.

If the full chapters exceed the budget, use `--route "CODE@LINE" "$QUOTE"` with the code and numeric source line from the current expansion. Refresh line choices when the source changes. Multiple choices can share a quote. The first pass reserves one complete line per selected chapter. Further requested lines have priority over general context. A line-specific goal stays open until that exact line is returned. Check each goal's `served` flag against the text. For a whole chapter this flag indicates the presence of some prose in that chapter. It cannot certify semantic coverage. Inspect unmatched text and ambiguous quotes, retain deferred outcomes and follow the returned continuation for context. After serving the chosen chapters, a brief can spend spare bytes on a single related line per selected guide when chapter vocabulary supports it. These lines are marked `supporting`. They cannot replace an explicitly requested chapter or change review status. No optional selector is needed.

## Resolve a knowledge gap

Stop searching when a second source adds no actionable detail. A brief groups open goal numbers under `project_checks` for this step. Keep any supported part. A missing reference does not block an authorized change or establish a new product rule.

1. **Find the missing decision.** State what should happen under one concrete condition and what must stay unchanged. Use the original request for intended behavior. Inspect the nearest working interaction, the state writer and the code or data that renders its result. For a new product, start from confirmed requirements and a minimal representative example. Separate proposed defaults from real service behavior.
2. **Choose the owner.** For a data change, trace one stable identity through the event, validation, write and resulting view. For a presentation change, derive the view from the same source without mutating domain data. For a visual direction, isolate the property that creates the effect, apply it at the smallest reusable layer and inspect it with actual content. For time-dependent behavior, choose one clock or event source and decide what happens on interruption, resumption and disposal.
3. **Build the smallest real path.** Prefer existing primitives and reversible local choices. If an absent service, permission or business rule would change a consequential outcome, keep that part open and complete the independent path. Never simulate a successful external action. Ask only for a decision the available evidence cannot settle.
4. **Test the contrast.** Exercise the condition and its nearest counterexample. Check the visible result and preserved state through the real interaction. Report what was observed and what remains uncertain. No extra plan, score, model call or project scan is required.

For example, a scheduler may need to show an unsaved proposal alongside a published schedule. Find which values the publish action actually consumes. Render a separate draft projection from the confirmed record and pending edits. Verify that cancel restores the published view and that a failed publish keeps the proposal editable. If no publish operation exists, deliver the authorized preview and identify the missing operation explicitly.

## Confirm the task

Save the task as JSON. This example reviews existing navigation and form behavior.

```json
{"intent":"review","scope":"page","query":"Inspect keyboard navigation and errors on the settings form","framework":"react","mode":"Operate","signals":["navigation","forms"],"work_modules":["navigation-review","form-review"],"work_links":[{"before":"navigation-audit","after":"form-audit"}]}
```

Run `python3 "$SKILL_ROOT/engine/mauforma.py" search "$TASK_JSON" --focus`. Omit `--focus` for complete rule and resource metadata. Inspect the suggested template, applicable rules, candidate and blocked capabilities, and product verification obligations. Confirm the intent and scope against the actual request, then add the chosen `template` (here `design-audit`) to the task before planning.

Record granted permissions in `permissions`, chosen capabilities in `selected`, existing capabilities under review in `observed` and rejected candidates in `declined`. An unresolved confirmed candidate blocks completion of resource selection, implementation and all verification steps, including audits. Search hints and permission alone leave the selection open.

## Start or resume delivery

For a confirmed task use a dedicated writable directory outside the Skill. Keep one writer per directory. Use the same command after interruption.

```sh
CLI="$SKILL_ROOT/engine/mauforma.py"
PLAN_JSON="$RUN_DIR/plan.json"
STATE_JSON="$RUN_DIR/state.json"
python3 "$CLI" start "$TASK_JSON" "$RUN_DIR"
```

This creates the plan and initial state once and returns the current step. A different task or revision requires explicit replanning. Check the actual working files before resuming. A checkpoint records workflow decisions and evidence, so save product edits in their own files first. If an update lost its reply, inspect the current step before repeating it.

- Use the current actions, inputs, obligations and required resources. Compact output shows rule IDs and outstanding section IDs. Use the full plan for rule details. Open optional references only for a specific unresolved decision.
- After inspection, append `--checkpoint` to the `read`, `complete` or `rewind` commands below. This replaces the state atomically and returns the next compact step. Never redirect that response into the state file. Use `next PLAN.json STATE.json --compact` for a read-only view.
- When a task has a reading limit, pass `--task-byte-target N` at creation. Compact delivery pauses the suggested reading queue at `paused-reading` when the next required item exceeds the remaining allowance. Keep completed work, report the pending requirement and avoid repeated calls. A checkpoint rejects a read beyond the saved target. An explicit target on a successful checkpoint changes the saved limit. Use `--reading-budget N` to size a single batch. These counts cover recorded guide and source bytes only. They cannot measure or cap provider usage.
- When testing is deferred, save implementation progress and leave verification pending. Resume it when requested. Reopen only affected decisions after a change. Do not start maintainer studies or repeat development to obtain missing measurements.

### Save a partial step

When a step spans several working changes, save the product files first. Record the actual ready step and a short private handoff. For an implementation step, for example,

```sh
python3 "$CLI" progress "$PLAN_JSON" "$STATE_JSON" implement \
  --saved "OrderEditor now retains unsaved values on validation failure" \
  --next "Connect the retry action to the existing save handler"
```

This replaces that step's previous note, with up to 600 characters per field. It grants no reading, completion or verification credit. On resume, `start` prefers the last annotated ready branch. Inspect `work_note` and the named files. At implementation, verification and delivery, `decision_context` carries forward earlier decisions. Follow any `state_path` in the state JSON for the complete text of a long decision. For a different branch in `in_progress_steps`, use `next PLAN.json STATE.json --compact --step ID`. Completion clears the note. Rewind clears notes on invalidated steps. A changed plan discards unfinished notes, so retain relevant facts separately before replanning. Keep secrets and user data out of notes.

Compact reads can offer the first outstanding chapters that fit a batch. `pending_sections` counts additional chapters of the same guide. Record only the returned chapter IDs using `--section`. Guides tied to accompanying source files stay together.

## Full output and manual state management

The following commands remain available for integrations and environments without hard links. For a new task only, the three commands below are the expanded equivalent of `start`. Never initialize over saved progress.

```sh
python3 "$SKILL_ROOT/engine/mauforma.py" plan "$TASK_JSON" > "$PLAN_JSON"
python3 "$SKILL_ROOT/engine/mauforma.py" init "$PLAN_JSON" > "$STATE_JSON"
python3 "$SKILL_ROOT/engine/mauforma.py" next "$PLAN_JSON" "$STATE_JSON"
```

1. Choose a step from `ready_steps`. Inspect its inputs, outputs and `resources.read_now`. Use `next PLAN.json STATE.json --step ID` to work on a particular ready branch. A `work_links` edge joins two explicitly selected specialist steps. In the example `form-audit` waits for `navigation-audit`. Editing templates use design steps that feed `resources`. Audits gather findings that feed `verify`.
2. Read up to three offered resources per batch. After inspection run `read PLAN.json STATE.json GUIDE_ID --step ID`. When a resource lists `required_sections`, use `excerpt GUIDE_ID SECTION_ID` and record the exact reading with `read PLAN.json STATE.json GUIDE_ID --step ID --section SECTION_ID`. For any indexed section, `excerpt GUIDE_ID SECTION_ID --token-budget 1200` emits a page of text plus its UTF-8 byte count. Pass the returned `next_cursor` with `--cursor` and the same budget until it is null. Count only completed sections toward this step. The byte cap conservatively bounds the excerpt text for byte-level tokenizers. JSON framing, prompt history, tools and completions consume additional host tokens. Several `--section` options may be supplied for one guide. A complete guide read uses its ID alone. Continue until the step has all its required knowledge. Optional links can inform a decision.
3. For `resources`, supply one `capability_resources` entry per selected capability. Give its mode (`adopt`, `adapt` or `original`), a reason and the actual source IDs for adoption or adaptation. Inspect chosen sources during implementation. A guide excerpt covers only the explicitly mapped source and its common requirements. Independent rule requirements still take precedence.
4. Record meaningful evidence under every key in the step's `produces` list. Write these under `outputs` in an evidence JSON file. Run `complete PLAN.json STATE.json STEP EVIDENCE.json`.
5. For verification, record an `assessment` and a `checks` entry with status and concrete evidence for each obligation. PASS, FAIL, NOT_TESTED, BLOCKED and NOT_APPLICABLE describe individual checks. An `accepted` assessment requires every applicable check to pass. `mandatory_obligations` identifies checks whose applicability the plan has already established. Elsewhere explain any NOT_APPLICABLE with the actual product condition. Record a nonempty blocker for an `incomplete` assessment. Repair failed work and repeat verification, including final refinement when the plan contains it. Delivery records REPORTED or INCOMPLETE.

For a smaller batch run `next PLAN.json STATE.json --reading-budget 6000`. This counts bytes in the offered resource paths or outstanding sections and reports accompanying `source_files` separately under `source_bytes`. The engine preserves reading order and includes both counts in the cap. If the first item alone exceeds the budget, the response sets `oversize_item` and offers that item by itself. Read each listed source before recording the resource, passing its exact path as a separate `read --source PATH` option.

When a later step requires the full guide, `next` lists previously read ranges under `reviewed_sections`. Run `remaining PLAN.json STATE.json GUIDE_ID --step ID --token-budget 1200` to read only the remaining text. Follow `next_cursor` through the last page, then run `read PLAN.json STATE.json GUIDE_ID --step ID` to record complete coverage. The reading budget counts only the remaining text for that guide.

Use `--byte-budget` on `excerpt` and `remaining` for the byte cap. The older `--token-budget` spelling has the same byte semantics. To check paginated coverage, save each page's `receipt` in order in a JSON array outside the Skill. Pass `--pages RECEIPTS.json` to the corresponding `read` command. For a scoped read, include its single `--section SECTION_ID`. The engine checks the body fingerprint, UTF-8 offsets and complete coverage before recording it. A short `--direct` excerpt cannot credit a longer subtree. Ordinary `read` records the host's declaration. Receipt validation establishes text coverage from the supplied records. Host behavior and actual model usage require separate observation.

For a bound section read, use `remaining PLAN.json STATE.json GUIDE_ID --step ID --section SECTION_ID --byte-budget 1200`. For a whole guide, omit `--section`. Page through the text, then pass the receipts to `read --pages RECEIPTS.json --require-bound-receipts` with the same step and section. The context includes the plan, graph revision, step, guide and section. Standalone `excerpt` receipts remain available for unbound coverage. Host observation is a separate source of evidence.

Use a discovery brief for a genuinely new design or a task explicitly asking for it. The investigation step loads the decision procedure. Example walkthroughs remain available when needed. Broad design branches handle composition, interaction and direction decisions. A page refinement keeps inherited navigation with a focus on destination and state continuity. If the confirmed task expands to navigation strategy or a conversational workspace, replan with the applicable signal. At verification, `verification_tools` lists executables to run for the applicable obligations. Open a tool's source when diagnosing or modifying that tool.

Pass `--task-byte-target N` to `next` to size the next batch against a task-wide byte target. The totals show guide text, accompanying source and page-covered bytes. If the next required item exceeds the remaining target, the CLI returns `MANDATORY_OVER_BUDGET` and the minimum increase for that item. The full output still offers the required item for paged reading or a higher target. This diagnostic mode does not enforce the compact delivery pause.

Without `--checkpoint`, each successful `read`, `complete` or `rewind` returns the **whole new state** on stdout. Use a new file and replace the previous state only on success. For example, after reading an offered guide:

```sh
python3 "$SKILL_ROOT/engine/mauforma.py" read "$PLAN_JSON" "$STATE_JSON" "$GUIDE_ID" --step "$STEP_ID" > "$STATE_JSON.next" && mv "$STATE_JSON.next" "$STATE_JSON"
```

## Correct or resume work

Use `rewind PLAN.json STATE.json STEP` to redo a decision within the same plan. It invalidates the step and every dependent result, including relevant verification. Independent siblings and prior reading records survive.

When the task, graph or step contracts change, run `replan OLD_PLAN.json OLD_STATE.json NEW_TASK.json`. Save its returned `plan` and `state` as a pair. `invalidated` identifies completed steps that need new work.

| Change | Retention |
| --- | --- |
| Same plan | All valid state, including completed verification. |
| Only selected, observed or declined capability decisions change | Reading records and completed investigation for the same task. Resource choices, implementation and verification are made again. |
| Only work modules or their ordering links change | Reading records and completed upstream work with identical contracts and retained prerequisites. Resource selection, implementation, verification and delivery are repeated. |
| Other task changes, including scope or permissions, or changed graph/workflow revision | Fresh state. |

Both revisions and the plan identity are checked at the CLI boundary. The host owns actual reading, tool actions, evidence collection and the serial replacement of state files.

## Locate knowledge

Use `node ID` for a node and its incoming links, `map DOMAIN` for a [domain map](../maps/README.md), and `resource QUERY` for concrete source. `search-sections QUERY` ranks bilingual topic and text matches and shows the best section from each matching guide first within each compatibility group. For a task with distinct issues, query each issue when the first results leave one uncovered. Use `excerpt GUIDE_ID SECTION_ID --direct` for the returned line range or omit `--direct` to include subheadings. `sections GUIDE_ID` lists headings, current ranges and subtree fingerprints. Named section addresses survive unrelated heading insertions. Older ordinal addresses such as `section-2` resolve against the current guide order.

### Automatic retrieval

Start with the original wording. The default engine uses only the Python standard library. It searches bilingual descriptions in [guide topics](guide-topics.json), chapter text, concepts and aliases. Each guide needs at least one English and Chinese description pair. Append an optional stable section ID as the third element to anchor that pair to a specific chapter. The index validates each address. Rebuild the optional vectors after changing a pair or address. Describe its responsibility in product language. Keep evaluation prompts and labels out of the catalog. Review `--explain` for contributions and check each user outcome independently. A matching phrase or similarity score alone cannot establish that a guide solves the problem.

An optional CPU index can recover candidates missing literal terms. Enable it explicitly on a trusted local directory outside the Skill. It costs memory and startup time and can also introduce irrelevant matches. Set it up once if suitable. The CLI never fetches models. In an isolated Python environment install `numpy`, `tokenizers` and `onnxruntime`. Place the pinned [quantized model](https://huggingface.co/Xenova/multilingual-e5-small/resolve/761b726dd34fb83930e26aab4e9ac3899aa1fa78/onnx/model_quantized.onnx) as `model.onnx` and [tokenizer](https://huggingface.co/Xenova/multilingual-e5-small/resolve/761b726dd34fb83930e26aab4e9ac3899aa1fa78/tokenizer.json) as `tokenizer.json` in `$MODEL_DIR`. Both files are checked against pinned SHA-256 digests before loading.

```sh
python3 "$SKILL_ROOT/engine/mauforma.py" semantic-index "$MODEL_DIR"
python3 "$SKILL_ROOT/engine/mauforma.py" search-sections "$REQUEST" --focus --semantic-index "$MODEL_DIR" --explain
```

Rebuild `topics.npz` when the descriptions change. Use the same option on `search TASK --focus`. Explicitly configured missing or stale indexes raise an error. Omit the option to use default retrieval. Only the topic vectors are persisted. Query vectors stay in memory.

### Matching user outcomes

For indirect requests or several outcomes, let the current agent identify what should change and what must keep working. If you know a suitable chapter, go directly to its brief. When a task crosses several areas, scan `decisions --chapters` once per revision. For a local ambiguity, use the short comparison below. Prefer a specific chapter whose instructions address the behavior. A key without a suffix selects a guide. To inspect just its headings, run `decisions --chapters KEY` with one or more guide keys. Preserve the request and quote an unambiguous source span per outcome. No other agent or model service is required.

```sh
REQUEST='Let me track file transfers and retry just the failed uploads.'
python3 "$SKILL_ROOT/engine/mauforma.py" search-sections "$REQUEST" --focus \
  --need 'track file transfers' 'transfer queue progress per file' \
  --need 'retry just the failed uploads' 'resume unresolved transfers after partial failure'
# Compare the passages before choosing.
python3 "$SKILL_ROOT/engine/mauforma.py" search-sections "$REQUEST" --focus --brief \
  --goal 'read-upload-and-attachments#s-manage-the-transfer-queue' 'track file transfers' \
  --goal 'read-upload-and-attachments#s-manage-the-transfer-queue' 'retry just the failed uploads'
```

For each `--need`, quote an unambiguous span and describe the intended behavior in up to 240 characters. Use guide terminology without assuming a new capability. Search compares the original words and the interpretation independently with bilingual topics and source sentences. Each need has up to three compatible alternatives, one per guide, with a source line and up to 256 UTF-8 bytes of text per alternative. The text can be a partial sentence. Read the selected chapter before acting. These alternatives never enter the reading queue automatically.

Inspect `unassigned_text` for omitted constraints. Lengthen ambiguous quotes, respect refused effects and carry excess needs forward. If no chapter fits, retain the original outcome. Keep `--need` separate from `--goal`, `--intent` and `--decision`. Use `--semantic-index` only with an existing prepared index.

Copy keys exactly. Stable chapter IDs must belong to their selected guide. Numeric positions cannot identify chapters in goals. An explicit choice has status `reader-selected`. This records the agent's judgment, without assuming the chapter solves the task. Inspect the text. If no instruction applies, look for a more relevant section or use `--goal '?' "exact phrase"`. If part applies, retain its address. On a follow-up brief, use `--partial NUMBER` to mark residual uncertainty for that outcome while preserving the excerpt. The flag takes a one-based readable goal number and only applies to this call. A plain guide choice uses the existing independent quote search. `decisions --outcomes` remains available for guide-only choices.

`--brief` returns one excerpt per distinct selected or located chapter and its source location. The combined excerpt text is capped at 4,096 UTF-8 bytes. Short chapters release unused space to longer ones while the output keeps the original priority order. Metadata is extra. When truncated, run the indicated `continue_with` arguments on the same CLI to read the full chapter. Use `excerpt` with paging for a strict reading budget. Briefs never advance a workflow or substitute for required reading receipts.

When you already have a key and still need a comparison, optionally attach a short `--cue NUMBER "behavior"` to each uncertain goal in the same brief. Use the user's exact words in the goal and describe the object, trigger and desired result in the language of the guides (usually English) in the cue. Preserve scope and polarity. Each number refers to one goal in order, starting at 1. Use at most three cues per call, up to 240 characters each. Skip cues when the answer is already clear.

Compare each outcome against an actionable sentence from the returned text. Check the trigger and result together. When a neighboring section has more specific guidance, read it once and change only the relevant key. If the issue is a truncated chapter, follow its continuation. If the material still lacks support, record the gap and use project evidence. Avoid repeated lookups for the same uncertainty.

`comparison.local_terms` counts distinct cue terms across visible prose, excluding headings and fenced examples. Zero overlap, or one shared term with a stronger rival, triggers review. Additional terms can appear in separate sentences. Each comparison offers at most two source passages (256 UTF-8 bytes each, up to 1,536 additional bytes per brief). A candidate needs two terms in one passage and must add new information. For an existing match, another guide must add at least two new terms. Rarer terms across chapters carry more weight. These are reading hints only. Check even unflagged choices for negation, missing conditions and misplaced examples.

Cues never alter original quotes, selection, permissions, ranking or receipts. Ambiguous, deferred, refused and incompatible goals retain their existing review status without comparisons. With detected exclusions, comparisons stay inside the goal's allowed guide. An unassigned goal stays open even if it has a candidate.

Omit `--brief` for the full ranking, including suggestions for vacant places. Task discovery with `search "$TASK_JSON" --focus` accepts the same goals and applies task constraints. Use `--explain` only with the full output.

- `unassigned_text` preserves remaining source text including context. Inspect it for missed constraints. Full output includes Unicode code point offsets with an exclusive end.

- `needs_review` lists one-based goal numbers. Lengthen ambiguous repeated quotes. For weak or absent local evidence, inspect the guide’s `chapter_options`. Read the most relevant entry with `excerpt GUIDE_ID SECTION_ID`. Use `sections GUIDE_ID` for nested headings. These choices do not certify coverage. Keep genuine gaps visible and inspect the product's own implementation and requirements.
- Keep refused or incompatible choices out of the work. Revisit deferred goals in a later batch with the original query. Each batch offers at most three compatible guides. No decision grants permission.
- `--goal` is separate from `--decision`, `--intent` and `--auto-intents`. Use plain `decisions` for the shorter legacy decision list. For a known reading preference without a source quote, pass `--decision KEY` instead.

Identify what needs to change, what must keep working, and where failure would matter. Choose up to three different decisions from the decisions list, ordered by importance. Prefer one per independent outcome before adding a supporting decision. Resolve implied needs from the actual context. Do not select a feature merely because the user ruled it out. Leave unrelated choices out.

Use `search "$TASK_JSON" --focus` with the same options to apply confirmed task constraints. Each named decision prioritizes its primary guide if compatible. Repeated destinations share a slot and search fills remaining places. Check `decisions` for unresolved choices (null), then inspect `blocked_guides` and `excluded_effects`. For more than three independent outcomes, carry the remaining ones to the next reading batch. Always check the suggested chapter before relying on a match. Selection here is only a reading preference.

For complex requests, first identify each independent user outcome and the behavior that must survive. Keep related conditions together. For example, a customer may say “I had to start over after the connection dropped, and there was no way to tell if it went through.” Preserve the original request and translate those symptoms into separate decisions.

```sh
python3 "$SKILL_ROOT/engine/mauforma.py" search-sections "$REQUEST" --focus \
  --intent "recover unsaved form input after a disconnect" \
  --intent "show submission status and prevent duplicate retries"
```

Both default and Focus search combine the whole request with proposed clauses. Supplying `--intent` replaces automatic splitting and gives those goals more weight. Use the same flags with `search "$TASK_JSON" --focus` to keep the task constraints. Omit Focus from `search-sections` for deeper candidates. Use `--auto-intents` to inspect the groups when automatic splitting finds multiple clauses. If the best chapters leave a decision open, look up just that decision using its trigger, expected behavior and relevant constraint. Avoid repeating an unchanged search.

With `--explain`, the first three selections show their relevance and the extra coverage they contribute. `score` measures the section alone. `selection_score` also reflects the other guides already chosen. The engine checks combinations of up to three guides in a shortlist, counting each shared signal once. Scores describe reading priority, without estimating confidence. Check the original scope and permissions before acting.

Maintain bilingual cue combinations in `core/retrieval-concepts.json`. A `purpose` exposes a decision to callers. Keep the first guide responsible for that choice. Use `terms` for distinctive anchors and `facets` for pairs of independent signals within a sentence. In `core/search-facets.json`, associate reusable vocabulary with guide responsibilities. A primary match supplies evidence and separate context can strengthen it. Set `requires_context` for specialist guides that also need independent supporting evidence. Keep example requests and evaluation labels out of both catalogs. Search metadata affects discovery only.

For maintainers, `validate` checks the graph, ownership, maps and workflow contracts. `audit-knowledge` lists editorial coverage and duplicate candidates. CI uses `audit-knowledge --require-full-review` to require current whole-guide coverage and attaches the JSON audit to `workflow-coverage`. `build-index OUT` generates disposable indexes outside canonical sources. The [legacy router](../knowledge/guides/reference-routing.md) remains available to older integrations.

For a phrase that should lead to a particular chapter, maintain its bilingual search terms under the guide's `section_aliases` in the domain's `nodes.json`. Key the list by the stable section ID from `sections GUIDE_ID`. These phrases affect search ranking. Plans still derive permissions and required reading from graph rules and user decisions.
