# Architecture / 系统架构

MauForma is a local, knowledge-driven design engineering Skill for coding agents, not an autonomous agent, service or mandatory runtime. 本文是面向维护者的架构导览，不是第二份执行规范。

![Conceptual architecture](assets/architecture.svg)

## Layers / 分层职责

| Layer | Canonical location | Responsibility |
| --- | --- | --- |
| Entry and dispatch / 入口与调度 | [SKILL.md](../SKILL.md) | Identify the task, preserve authority and choose the smallest sufficient path. |
| Retrieval / 检索 | [engine](../engine/), [core](../core/) | Bilingual concepts, facets, compatible section ranking and intent coverage. |
| Work engine / 工作引擎 | [workflows](../workflows/), [workflow guide](../core/WORKFLOW.md) | Compose template steps and specialist dependencies; record evidence and resume when needed. |
| Knowledge / 知识网络 | [maps](../maps/README.md), [knowledge](../knowledge/) | Canonical guides, stable node identifiers, typed relations and rule ownership. |
| Capability resources / 能力资源 | [resources](../resources/), [laboratory](../laboratory/README.md) | Select compatible implementations, reference studies and diagnostics. |
| Verification / 验证 | [review](../core/REVIEW.md), [evaluation](../verification/evaluation/README.md) | Product acceptance, repository regression and optional research evidence. |

## Execution / 执行机制

Direct and Focused tasks can use guides without creating task files. Design tasks choose a product direction and build one usable path; Review is read-only unless edits are authorized; Research is explicitly requested and separate from ordinary delivery.

For longer work the optional CLI composes a plan from the task, template, work modules and links. The host performs the actual reading, edits and tests. State records decisions and dependencies, not a live model session. Checkpoints update the state atomically under a single-writer policy. Rewind invalidates dependent results; replan handles changed contracts. See the [workflow contract](../core/WORKFLOW.md) for commands and exact retention semantics.

## Authority and portability / 权限与通用性

Explicit user requirements, confirmed decisions and working contracts precede Skill guidance. Search results do not grant permission, authorize edits or activate capabilities. The host owns its model, tools, workspace and permissions. No separate account or model is needed. If the Python CLI is unavailable, the same guides and maps support manual execution; unavailable verification remains open.

## Boundaries / 边界

The diagram describes conceptual responsibilities, not a mandatory pipeline for every task. The retrieval engine is local and is not a remote LLM service. Reading receipts establish recorded text coverage, not model attention or provider token use. CI checks engineering behavior; product acceptance needs actual product evidence, and comparative efficacy needs independent study.

See [knowledge system](KNOWLEDGE-SYSTEM.md), [getting started](GETTING-STARTED.md) and [capabilities](CAPABILITIES.md).
