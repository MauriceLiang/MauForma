<div align="center">

# MauForma

**Design with intent. Build with precision.**

A design and frontend engineering skill for coding agents.<br>
Distinctive interfaces, coherent interactions, purposeful motion.

[English](README.md) · [简体中文](README.zh-CN.md)

[Quick start](#quick-start) · [Capabilities](#capabilities) · [Explore](#explore)

</div>

## Overview

MauForma helps agents turn real product requirements into thoughtfully designed Web experiences. It brings together design judgment, frontend implementation and visual review in a single skill.

Content determines composition. Interaction determines motion. The product determines its own visual language. MauForma is neither a fixed aesthetic nor a component library: it adapts to the task, the existing system and the user's direction.

## Capabilities

| Capability | Purpose |
| :--- | :--- |
| **Product experience** | Information architecture, user journeys and task-oriented interactions. |
| **Visual craft** | Content-led composition, art direction, typography, color, depth and material. |
| **Design systems** | Coherent components, semantic tokens, responsive layouts and accessible states. |
| **Motion & continuity** | Shared elements, spatial transitions, coordinated feedback and creative choreography. |
| **Frontend engineering** | Framework-aware implementation, component selection and authorized design fidelity. |
| **Design verification** | Real-page critique, browser evidence, interaction regression and iterative refinement. |

From focused workspaces and data applications to editorial experiences, brand websites and immersive storytelling. Supports React, Vue, Svelte, Angular, Solid, Astro and standard Web technologies, including Web interfaces in Electron and Tauri. Native UI frameworks are outside its direct implementation scope.

## Quick start

Clone or copy MauForma into a subdirectory of your coding agent's configured Skill root.

```bash
git clone https://github.com/MauriceLiang/MauForma.git mauforma
```

Invoke `mauforma` using your agent's Skill mechanism. If it discovers no Skills, give the agent the actual path to [SKILL.md](SKILL.md) and ask it to read the relevant linked files. Both routes use the same entrypoint, the current workspace and its granted permissions. MauForma needs no separate account, API key, model, plugin or agent session. Your agent uses its own normal setup.

For example:

> Use mauforma to refine this interface. Preserve its functionality and visual identity, improve the composition, and verify the actual interactions.

[SKILL.md](SKILL.md) is the single agent entrypoint. It selects relevant guidance and tools from the local library, without requiring a particular UI or animation library.

## How it works

**Match the work to its scope**

Fix a bounded issue at its source or look up a specific chapter for a feature. For a new screen, make [product decisions](core/DESIGN.md), build one complete path and [critique the rendered result](core/REVIEW.md). Reviews preserve the original code. Comparative studies run separately.

For longer tasks, the [optional workflow](core/WORKFLOW.md) supports `start` to open or resume a task, `progress` to record unfinished work and `--checkpoint` to save an update and see the next step.

## Explore

| Resource | |
| :--- | :--- |
| [Design craft](knowledge/guides/design-craft-loop.md) · [Advanced design](knowledge/guides/advanced-design-craft.md) | Design direction and composition |
| [Component systems](knowledge/guides/component-library-first-gate.md) · [Figma fidelity](knowledge/guides/figma-fidelity-workflow.md) | Implementation guidance |
| [Motion craft](knowledge/guides/motion-craft-and-continuity.md) · [Spatial continuity](knowledge/guides/spatial-motion-continuity.md) · [Motion vocabulary](knowledge/guides/expressive-motion-vocabulary.md) | Interaction and choreography |
| [Design studies](laboratory/examples/design-studies/README.md) · [Creative scenes](laboratory/examples/creative-scenes/README.md) | Original runnable references |
| [Motion Continuity Lab](laboratory/diagnostics/motion-continuity-lab.html) · [Liquid Glass](knowledge/guides/liquid-glass-optics.md) | Optional specialist exploration |
| [Knowledge maps](maps/README.md) · [Workflow](core/WORKFLOW.md) · [Laboratory](laboratory/README.md) | Knowledge, task planning and runnable experiments |
| [Reference routing](knowledge/guides/reference-routing.md) · [Execution handbook](knowledge/guides/execution-handbook.en.md) · [Tools](knowledge/guides/skill-gap-workflows.md) | Task-specific resources |

## Quality assurance

[Browser QA](knowledge/guides/browser-qa-protocol.md) and [motion rehearsal](knowledge/guides/motion-rehearsal-and-evidence.md) support evidence-based refinement. [Repository checks](.github/workflows/skill-quality.yml) verify the Skill's contracts and example behavior; actual product quality still requires real product review.

[Execution boundaries](knowledge/guides/semantic-boundaries.en.md) · [中文规范](knowledge/guides/semantic-boundaries.zh-CN.md) · [Structured contract](resources/data/semantic-boundary-contract.json)

## Acknowledgments

Inspired by the work of Stageshow, Scrolltide, the broader design community and open Web standards. Full [credits and third-party notices](ACKNOWLEDGMENTS.md).

[GitHub Releases](https://github.com/MauriceLiang/MauForma/releases)
