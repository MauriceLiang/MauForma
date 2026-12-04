# Knowledge editorial governance

A guide has one primary responsibility; a cross-reference is not a second authority. Keep global contracts, contextual rules, methods, implementation examples and evidence criteria distinct. Preserve stable knowledge IDs, source provenance, exceptions, prohibitions and acceptance conditions when editing. A shorter text is not automatically better.

First ownership pass:
- Component library selection and authorization: `knowledge/guides/component-library-first-gate.md`.
- Shared component architecture and APIs: `knowledge/guides/component-first.md`.
- Cross-control visual consistency and native popup evidence: `knowledge/guides/component-consistency-and-selection-gate.md`.

Use `engine/mauforma.py audit-knowledge` to locate exact and near-duplicate candidates and long sections. Similarity is lexical, not a semantic verdict. For each candidate compare obligation, scope, authority, exception, timing, actual outputs and verification. Choose keep (different intent), link (same canonical rule), split (different reusable claims), merge (identical obligation), or revise (contradiction). Never delete from score alone. Preserve mandatory knowledge paths and section-level references; run graph validation and the full regression suite after changes. Document the canonical decision in the guide, not a growing incident log.
