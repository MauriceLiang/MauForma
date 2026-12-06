# Full-source handoff and authorized external references

Use this procedure when the request includes a reproducible source handoff. Start from the authorized running implementation. If the user requests an original runnable reference, build and test that reference before exporting it. Limit the export to approved source and assets. Keep proprietary templates, unlicensed assets, private files and customer data outside the handoff. Use an attachment for a long export.

## Selection and outside catalogs

Search the local original scene catalog by interaction, shape, purpose, available media and cost. Compare a simpler alternative. For a licensed external library connected by the user, inspect its declared search/retrieve capabilities and terms first. Search using two or three interaction/shape terms, retrieve only the chosen source within entitlement and authorization, keep it in the user workspace, respect quota and attribution; do not add mandatory paid dependencies or copy restricted material into the Skill. If unavailable, use local originals or build from scratch. No external service is necessary, and no specific MCP entitlement is bundled.

## Production sequence

1. State product, visitor, core moment, content structure, target stack, supported views and approved source provenance.
2. Identify the load-bearing mechanism and exact dependency/asset versions, commands, content keys and palette tokens.
3. Build the base and verify actual behavior; change content, media and scoped tokens, not the working mechanism without reason. Keep no old brand names, fake facts, dead controls or source download hotlinks. Mark illustrative content and missing production services.
4. Export individually approved text files and list required local assets, dimensions, formats, licenses and missing media. Before exporting, review each file and any separate brief for rights, publication scope, private or customer data, credentials and secret-bearing configuration. Exclude environment files, credentials, private data, restricted templates and secret-bearing configuration from both inputs. Use only approved material in the brief, including when the user provides it outside the project root. Verify the resulting handoff and the source manifest before sharing.
5. Include exact files with fenced code, explicit run steps and acceptance conditions. Reproduce the supplied baseline before altering it; if a builder cannot preserve the stack, request approval for the port and re-test. File order, font/palette/content keys, dependency declarations and asset paths must agree.

Example:

```bash
python3 verification/tools/export_source_handoff.py --root ./my-authorized-project --file index.html --file src/app.js --file package.json --brief ./brief.md --output ./handoff.md
```

A builder using browser-only tools may need assets uploaded manually; a local coding agent can use the existing project. Do not shorten a source-complete prompt without declaring missing files. The exporter checks and hashes the files passed with `--file`. It reads `--brief` as UTF-8 and inserts its Markdown in the Brief section outside the source manifest. Apply the same review to the brief before invoking the exporter. Assess dependency completeness, legal permission, behavior and visual quality separately and include authorized media separately. Builder-specific notes are conditional on its actual stack and available tools; never claim the builder has run.

## Evidence

For independent quality comparison follow the [real-project benchmark](real-project-benchmark.md). For creative scenes add story comprehension, composition, originality, motion continuity, actual interaction and resource cost to the review criteria.
