# Knowledge editorial governance

A guide has one primary responsibility; a cross-reference is not a second authority. Keep global contracts, contextual rules, methods, implementation examples and evidence criteria distinct. Preserve stable knowledge IDs, source provenance, exceptions, prohibitions and acceptance conditions when editing. A shorter text is not automatically better.

First ownership pass:
- Component library selection and authorization: `knowledge/guides/component-library-first-gate.md`.
- Shared component architecture and APIs: `knowledge/guides/component-first.md`.
- Cross-control visual consistency and native popup evidence: `knowledge/guides/component-consistency-and-selection-gate.md`.

Use `engine/mauforma.py audit-knowledge` to locate exact and near-duplicate candidates and long sections. Similarity is lexical, not a semantic verdict. For each candidate compare obligation, scope, authority, exception, timing, actual outputs and verification. Choose keep (different intent), link (same canonical rule), split (different reusable claims), merge (identical obligation), or revise (contradiction). Never delete from score alone. Preserve mandatory knowledge paths and section-level references; run graph validation and the full regression suite after changes. Document the canonical decision in the guide, not a growing incident log.

Additional canonical ownership: `semantic-copy-hygiene.md` owns general information necessity; `title-prefix-role-gate.md` owns all-level title relationship decisions and evidence; `page-header-antipatterns.md` owns operational H1 cases and specialist patterns. `semantic-spacing-rhythm-gate.md` owns relationship selection, `spacing-regression-protection-gate.md` owns before/after preservation, and `proactive-visual-defect-discovery-gate.md` owns baseline-free diagnosis. Cross-references retain the mandatory rules without repeating their reasoning. These are reviewed families, not proof that the entire library is deduplicated.

[Reviewed editorial families](families.json) explicitly separate component strategy, heading/copy, spatial rhythm, motion and verification roles. Every active rule has one authoritative guide owner derived from the graph; policy authority and evidence may share a guide but remain distinct rule IDs. `validate` checks ownership metadata and `audit-knowledge` returns the current ownership map. A case or optional checklist cannot silently become an additional source of mandatory rules. Actual semantic review remains required when changing wording or merging content.
