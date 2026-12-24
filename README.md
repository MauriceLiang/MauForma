<div align="center">

# MauForma

**Design with intent. Build with precision.**

A knowledge-driven design engineering Skill for coding agents.<br>
Distinctive interfaces. Coherent interactions. Purposeful motion.

[English](README.md) · [简体中文](README.zh-CN.md)

[Quick start](#quick-start) · [Capabilities](#capabilities) · [Explore](#explore)

</div>

## Overview

MauForma connects product understanding, design judgment, knowledge retrieval, frontend implementation and rendered review in one Skill. It helps the coding agent turn actual requirements into distinctive Web experiences rather than reproduce a predetermined aesthetic.

Content determines composition. Interaction determines motion. The product determines its own visual language. The existing system and user direction define the boundaries.

## Capabilities

| Capability | Purpose |
| :--- | :--- |
| **Product experience** | Information architecture, user journeys and task-oriented interactions. |
| **Visual craft** | Content-led composition, art direction, typography, color, depth and material. |
| **Design systems** | Coherent components, semantic tokens, responsive layouts and accessible states. |
| **Motion & continuity** | Shared elements, spatial transitions, coordinated feedback and creative choreography. |
| **Frontend engineering** | Framework-aware implementation, component selection and authorized design fidelity. |
| **Design verification** | Real-page critique, browser evidence, interaction regression and iterative refinement. |

For workspaces, data applications, editorial experiences, brand sites and immersive storytelling. Supports React, Vue, Svelte, Angular, Solid, Astro and standard Web technologies, including Web interfaces in Electron and Tauri. Native UI is outside its direct implementation scope.

## How it works

![MauForma architecture](docs/assets/architecture.svg)

The single [Agent entrypoint](SKILL.md) identifies the task and its authority. Bilingual, multi-intent section retrieval connects the request to relevant knowledge and compatible resources. Focus suggests up to three guides, surfaces uncovered intentions and supports progressive reading. The optional work engine composes steps, preserves decisions and supports resumable delivery.

For a request like “Let me retry failed uploads and keep my selection when I change pages,” the agent can compare [source passages for each outcome](core/WORKFLOW.md#matching-user-outcomes) with `--need`. It reads the chosen chapters together with `--brief` and checks missing details against the project.

| Path | When to use |
| :--- | :--- |
| Direct | Repair a bounded defect at its source. |
| Focused | Resolve a component or feature decision. |
| Design | Shape a new or substantially changed product surface. |
| Review | Inspect and report; edits require authorization. |
| Research | Run explicitly requested comparative studies separately. |

Small tasks need no planning files. Longer tasks can use checkpoints and reading budgets. The host agent retains its own model, tools and workspace. See [architecture](docs/ARCHITECTURE.md) and [knowledge system](docs/KNOWLEDGE-SYSTEM.md).

## Quick start

Clone or copy MauForma into a subdirectory of your coding agent's configured Skill root.

```bash
git clone https://github.com/MauriceLiang/MauForma.git mauforma
```

Invoke `mauforma` through the host's Skill mechanism. If discovery is unavailable, give the agent the actual path to [SKILL.md](SKILL.md). No extra account, API key, model, plugin or agent session is required. Python is optional for the local CLI; the guides remain usable without it.

> Use mauforma to refine this interface. Preserve its functionality and visual identity, improve the composition, and verify the actual interactions.

[Installation and task examples](docs/GETTING-STARTED.md) · [Workflow reference](core/WORKFLOW.md)

## Explore

| Resource | What to explore |
| :--- | :--- |
| [Design craft](knowledge/guides/design-craft-loop.md) · [Figma fidelity](knowledge/guides/figma-fidelity-workflow.md) | Design decisions and authorized implementation |
| [Original design studies](laboratory/examples/design-studies/README.md) | Product compositions and complete interactions |
| [Two views of the tide](laboratory/examples/tide/index.html) · [Offline screenshot viewer](laboratory/diagnostics/sightline.html) | Compare task-specific compositions and inspect visual hierarchy locally |
| [Paper Room](laboratory/examples/press/README.md) | One print collection as a gallery, a proofing studio and a production schedule |
| [Spatial continuity](laboratory/examples/design-studies/continuity/index.html) · [Cross-document study](laboratory/examples/design-studies/continuity/documents/index.html) | Shared identity and transitions |
| [Creative scenes](laboratory/examples/creative-scenes/README.md) | Scroll choreography, media and rendering |
| [Glisse showcase](laboratory/examples/glisse-showcase/README.md) · [Motion Continuity Lab](laboratory/diagnostics/motion-continuity-lab.html) | Optical materials and motion diagnostics |
| [Component systems](knowledge/guides/component-library-first-gate.md) · [Advanced design](knowledge/guides/advanced-design-craft.md) | Component selection and art direction |
| [Motion craft](knowledge/guides/motion-craft-and-continuity.md) · [Spatial continuity guide](knowledge/guides/spatial-motion-continuity.md) · [Motion vocabulary](knowledge/guides/expressive-motion-vocabulary.md) | Interaction and choreography |
| [Optical liquid glass](knowledge/guides/liquid-glass-optics.md) · [Motion rehearsal](knowledge/guides/motion-rehearsal-and-evidence.md) | Optional optics and motion evidence |
| [Reference routing](knowledge/guides/reference-routing.md) · [Execution handbook](knowledge/guides/execution-handbook.en.md) · [Tools](knowledge/guides/skill-gap-workflows.md) | Task-specific guidance |

[Launch the laboratory](laboratory/README.md) · [Full capability guide](docs/CAPABILITIES.md) · [Knowledge maps](maps/README.md)

## Quality assurance

[Repository CI](.github/workflows/skill-quality.yml) checks knowledge ownership, retrieval, workflow contracts and runnable examples. [Product review](core/REVIEW.md) requires evidence from the actual target. Independent visual review and controlled Agent comparisons are distinct from repository checks; see the [evaluation protocol](verification/evaluation/README.md). [Browser QA](knowledge/guides/browser-qa-protocol.md) supports evidence-based refinement. No unmeasured efficacy or token savings are claimed.

## Documentation

[Architecture](docs/ARCHITECTURE.md) · [Getting started](docs/GETTING-STARTED.md) · [Knowledge system](docs/KNOWLEDGE-SYSTEM.md) · [Capabilities](docs/CAPABILITIES.md) · [Contributing](docs/CONTRIBUTING.md)

[Execution boundaries](knowledge/guides/semantic-boundaries.en.md) · [中文规范](knowledge/guides/semantic-boundaries.zh-CN.md) · [Structured contract](resources/data/semantic-boundary-contract.json)

## Acknowledgments

Inspired by Stageshow, Scrolltide, the broader design community and open Web standards. Full [credits and third-party notices](ACKNOWLEDGMENTS.md).

[GitHub Releases](https://github.com/MauriceLiang/MauForma/releases)
