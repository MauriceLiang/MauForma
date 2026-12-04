# Resource library

Resources are actual sources, references, or runnable studies; they are not mandatory design rules. The graph IDs in knowledge/ are the retrieval authority. Keep pinned third-party files in resources/vendor/. See [layout policy](layout-policy.json) for ownership. Runnable diagnostic HTML and associated scenario/license assets live in laboratory/diagnostics/; styles, schemas, generation templates, reference provenance and fixtures each have a dedicated directory. No duplicate implementation or source copy.

- [Glisse component source index](components/glisse.md): 23 React component families, source paths and upstream provenance; other frameworks use mechanisms, not React dependencies.
- [Study catalog](data/design-study-catalog.json): seven design studies plus nine technique studies. None is automatically an independently curated production result.
- [Creative scene catalog](data/creative-scene-catalog.json): original procedural references, not licensed commercial template redistributions.
- [External cases](data/external-design-cases.json): reference metadata; inspect live source under authorization.
- [Motion recipes](data/motion-effects.json): proposed recipes, not 123 verified production animations. Never silently use an experimental demo as a production default.
- [Laboratory](../laboratory/README.md): browsable actual examples and diagnostics.

Resource maturity and suitability are independent: source provenance or CI does not certify visual quality. Only real target-browser evidence and documented independent visual review may promote a resource to curated. Retired plastic-glass code must remain absent.
