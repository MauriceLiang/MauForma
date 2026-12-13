# Knowledge system / 知识体系

MauForma organizes reusable design and engineering knowledge around stable identifiers and typed relationships. It retrieves the relevant decision, not an entire library by default. 本文介绍知识组织及检索机制；实际规则以对应的知识正文和入口为准。

## Canonical sources / 权威来源

- [knowledge](../knowledge/): domain node metadata, guides and editorial governance.
- [maps](../maps/README.md): generated human-readable domain views; do not edit generated maps as canonical rules.
- [retrieval concepts](../core/retrieval-concepts.json) and [search facets](../core/search-facets.json): reusable bilingual discovery vocabulary and guide responsibilities.
- [resources](../resources/): implementation sources, data, schemas, styles, templates and reference material.
- [laboratory](../laboratory/README.md): runnable studies, diagnostics and fixtures, with distinct evidence status.

The ten domains cover core, product, composition, visual, components, interaction, motion, materials, engineering and quality. Stable IDs link nodes; guide sections have named addresses and fingerprints. Rules have canonical owners; related guidance should link rather than create competing definitions.

## Retrieval / 检索

The engine ranks bilingual section matches, considers compatible resources, and uses whole-request and individual clause evidence. Focus selects up to three compatible guides and reports coverage, excluded effects and uncovered reasons. Explicit intents replace automatic splitting when the host identifies separate outcomes. Scores are ranking signals, not confidence values or authorization.

Example from the Skill root:

```sh
python3 engine/mauforma.py search-sections "Preserve input and avoid duplicate submission" --focus
python3 engine/mauforma.py sections GUIDE_ID
python3 engine/mauforma.py excerpt GUIDE_ID SECTION_ID --byte-budget 1200
```

Replace IDs with actual results. Continue with returned cursors for paginated text. Required reading can exceed a suggested batch; do not waive obligations merely to fit a budget. Byte counts measure recorded source text, not total model usage. [Workflow guide](../core/WORKFLOW.md) specifies receipts, remaining reads and task-level limits.

## Maintenance / 维护

Update canonical guidance and metadata together. Keep example prompts and evaluation labels out of retrieval vocabulary. Review semantic overlap and canonical ownership rather than blindly deleting similar text. Regenerate derived indexes from sources and validate the graph.

```sh
python3 engine/mauforma.py validate
python3 engine/mauforma.py audit-knowledge --require-full-review
python3 engine/mauforma.py build-index /path/to/output
```

The [evaluation guide](../verification/evaluation/README.md) describes default and Focus benchmarking, independent holdouts and workflow matrix checks. Passing fixed regression cases is not proof of generalization.
