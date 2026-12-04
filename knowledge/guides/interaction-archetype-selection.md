# Interaction archetypes — choose the workflow before the widget

Apply during the design decision stage for new or broadly polished work, and to affected interactions in a scoped fix. Preserve approved API, permission, persistence, destructive-operation and accessibility contracts. Design a better task path, not merely a shorter one.

## 1. Identify the real task and its cost
For the key workflow, map entry/context → find/choose → act/edit → validate/commit → feedback/recovery → return or continue. Identify frequency, risk, reversibility, transaction scope, information needs, device/input and dependencies. Observe current steps from the actual app where available; identify repeated navigation, redundant confirmations, needless modal layers, excessive competing actions, lost selection or unhelpful state changes. Compare an alternative. Count meaningful user actions, context switches, re-entry/rework, waiting/uncertain state and error recovery, not raw clicks alone. Necessary confirmation, validation, permission and reading time are valuable. Never optimize these away. Do not claim measured time savings from a conceptual flow.

## 2. Choose interaction patterns by context
| Pattern | Appropriate use | Trade-off / conditions |
| --- | --- | --- |
| Direct action / switch | Frequent independent, low-risk reversible operation | Actual persistence feedback, disabled/pending, error/rollback; no silent destructive action |
| Inline edit | Short local field with visible context | Distinguish editing/display, keyboard/IME, clear commit/cancel, error, blur behavior; no accidental submit |
| Row action / contextual menu | Object-scoped operations on collections | Frequent actions discoverable without hover alone; menu placement, keyboard, touch, focus return |
| Popover | Brief contextual choices or lightweight input | Anchor and dismissal, no loss of unsaved input, avoid nesting complex workflows |
| Disclosure | Secondary information or less frequent controls | Keep critical status, safety and primary operations visible; accessible toggle and actual content |
| Drawer / inspector | Detail or edit while retaining collection/canvas context | Width, scroll/focus, unsaved edits, selection consistency, close/return |
| Dialog | Focused decision, blocking transaction or important confirmation | Explicit purpose, focus trap when modal, accessible title, safe defaults, cancel and restore focus; not default for every edit |
| Dedicated page / wizard | Long, complex, multi-step or deep-linkable task | Progress, draft persistence, validation, back/forward, recovery; avoid gratuitous stages |
| Undo / recovery | Genuine reversible operations | Actual backend/transaction support, discoverable time window, confirmation for irreversible/high-risk actions; never promise undo not implemented |
| Other / hybrid | Real task calls for another interaction | State reasoning, evidence and semantics, not arbitrary pattern |

Match primary/secondary/tertiary actions and placement to real task priority. A navigation destination is a link; an operation is a button. Use inline or context actions where appropriate, not a toolbar full of equivalent primaries. Never hide primary actions in hover-only menus or remove legitimate shortcuts for expert users. Retain safe escape, focus, target size and status. Choose existing accessible component primitives once the interaction pattern is decided.

## 3. Responsive interaction, not only reflow
Use declared supported devices/widths and input modes. Desktop master-detail can become a drill-in view on narrow screens; preserve selected identity, return/back, list filter, scroll and focus where meaningful. An inspector can become a sheet or full-screen editor when appropriate. Context menus must be discoverable on touch/keyboard; no hover-only critical path. Large tables may use meaningful horizontal scroll, priority columns or row-detail routes rather than losing data. Canvas workspaces should preserve usable central area and tool access; touch gestures must not be the only way to operate. Do not force phone support on a desktop-only product or transform a working layout unnecessarily. Verify narrow/zoomed, long content, input methods and state persistence at the actual supported sizes.

## 4. Implement complete states and test task outcomes
For real operations test the normal path plus relevant validation, pending, success/failure, retries, cancel, interruption and recovery. If async, prevent duplicate submission and handle stale responses; keep server outcome honest. Test actual route/data and component behavior, not just screenshot or mock. Verify keyboard and focus return, browser navigation and state continuity. For gestures/motion choose an appropriate mechanism and respect reduced motion. Use a concise before/after task trace: entry and steps, context transitions, result, risk/confirmation and recovery, actual evidence. In new work compare intended alternatives and the implemented path; don't fabricate a before-state.

In existing page review, record `interactionSelection`: taskTrace, chosenPattern, alternativeEvidence, riskRecoveryEvidence, responsiveInteractionEvidence, actualBehaviorEvidence. The chosenPattern uses a descriptive string (including hybrid or new patterns); not a closed whitelist. A no-op/read-only task can record its navigation/reading flow and relevant not-applicable reasons. For narrow fixes use a scoped trace and do not redesign unrelated tasks. The review validator checks evidence completeness only. The Agent must perform actual task execution and observe outcomes to claim verification. No universal interaction count, mandatory inline editing or ban on dialogs. Prefer genuine user benefit over minimizing a metric.
