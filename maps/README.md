# MauForma knowledge maps

This is a human navigation entrypoint; the Agent uses the generated graph and task retrieval, not bulk reading. These Markdown links work in ordinary Git browsers and Obsidian. Node metadata uses stable IDs rather than file paths as relation targets.

| Domain | Metadata | Starting guide |
| --- | --- | --- |
| [Core](core.md) | [nodes](../knowledge/core/nodes.json) | [Workflow](../core/WORKFLOW.md) |
| [Product](product.md) | [nodes](../knowledge/product/nodes.json) | [Product experience](../knowledge/guides/product-experience-integration.md) |
| [Composition](composition.md) | [nodes](../knowledge/composition/nodes.json) | [Layout](../knowledge/guides/layout-archetype-selection.md) |
| [Visual](visual.md) | [nodes](../knowledge/visual/nodes.json) | [Art direction](../knowledge/guides/advanced-design-craft.md) |
| [Components](components.md) | [nodes](../knowledge/components/nodes.json) | [Component first](../knowledge/guides/component-library-first-gate.md) |
| [Interaction](interaction.md) | [nodes](../knowledge/interaction/nodes.json) | [Interaction choices](../knowledge/guides/interaction-archetype-selection.md) |
| [Motion](motion.md) | [nodes](../knowledge/motion/nodes.json) | [Continuity](../knowledge/guides/spatial-motion-continuity.md) |
| [Materials](materials.md) | [nodes](../knowledge/materials/nodes.json) | [Actual optical glass](../knowledge/guides/liquid-glass-optics.md) |
| [Engineering](engineering.md) | [nodes](../knowledge/engineering/nodes.json) | [Frameworks](../knowledge/guides/framework-support-matrix.md) |
| [Quality](quality.md) | [nodes](../knowledge/quality/nodes.json) | [Visual QA](../knowledge/guides/visual-qa.md) |

Generate a linked domain map from the canonical nodes with `python3 engine/mauforma.py map motion`. The checked-in maps are generated views and CI checks them against the graph; the map uses relative links from maps/. Generate all indexes using `python3 engine/mauforma.py build-index /path/to/output`. Reverse relations and exact resources are available through `node ID`; all graph data through `index`. Do not edit generated indexes as knowledge sources.

For the human-facing overview, see [knowledge system](../docs/KNOWLEDGE-SYSTEM.md) and [architecture](../docs/ARCHITECTURE.md). For multi-intent retrieval use the section-search and Focus commands documented in [WORKFLOW.md](../core/WORKFLOW.md); the maps remain generated navigation views rather than a second rule source.
