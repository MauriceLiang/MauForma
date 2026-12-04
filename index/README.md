# Generated indexes

Do not maintain a second hand-written knowledge database. Run:

```sh
python3 engine/mauforma.py build-index /path/to/task-local/index
```

This creates nodes.json, relations.json, backlinks.json, sections.json, search.json, domains.json, document-links.json and a graph-revision manifest. The engine normally compiles directly from canonical domain metadata, so stale generated caches cannot alter routing. The legacy resources/data/reference-routing.json is a generated compatibility projection and is checked by CI. The domain Markdown maps are human navigation, not authoritative rule copies.
