# Rules HTML and JSON

The canonical public webpage is https://htki.de/rules/. Its machine-readable
edition is https://htki.de/rules/rules.json, linked in the page navigation and
an HTML `rel="alternate"` link. Both files are generated from the single
maintained `scripts/rules/source.html` source. The existing page layout and
full wording are preserved. No browser JavaScript is needed to read the rules.

## Editing and release

1. Edit `scripts/rules/source.html`, including the visible Rules version/date
   and change-history entry. Keep existing identifiers stable. Add meaningful,
   unique IDs to new sections and individual rules. Never renumber existing IDs.
2. Generate both editions with the existing XvX virtualenv:
   `/home/magnetix/projects/xvx/xvx-venv/bin/python scripts/rules/generate.py`.
3. Run the same command with `--check`, and run
   `/home/magnetix/projects/xvx/xvx-venv/bin/python -m unittest discover -s tests -v`.
4. Commit the source, both outputs and any required generator changes together.
   Use the existing protected push and deployment workflow. The deployment script
   validates both outputs using the generator from the exact selected committed
   release before any server staging. Missing or stale outputs stop publication.
   CI performs the same consistency and content-preservation checks.
5. Independently retrieve the public HTML and JSON over verified HTTPS. Check
   the JSON `rules_version` against the page version and `htki-rules-version`
   metadata, and compare `source_sha256` against the page's
   `htki-rules-source-sha256` metadata. Verify both downloaded files against the
   release bytes. On mismatch, hold the result and retry both documents;
   never combine documents from different releases or report completion.

The deploy script uses the existing XvX interpreter by default. `HTKI_PYTHON`
may select another existing interpreter on a different deployment workstation.
No additional Python packages or environment are required by the generator.
The scoped release archives committed public `rules/` files; the maintained
source and build code under `scripts/` are excluded from public deployment.

## JSON contract (schema version 1.0)

- `schema_version` versions the JSON structure; `rules_version` is exactly the
  webpage's Rules version. `modified` preserves its displayed date.
- `canonical_source`, `json_url` and `domain_whitelist_url` identify the existing
  public sources. The whitelist remains independently maintained; its entries
  are neither copied nor changed by this generator.
- `source_sha256` identifies the UTF-8 bytes of the maintained source and also
  appears in generated HTML metadata.
- `sections` preserves **all** main-page content in document order, including
  startup instructions, numbered rules, later additions, tables, examples and
  change history. Top-level IDs match page anchors; `source_url` links to them.
  The original `revision-*` entries are represented as `type: "revision"`;
  they are change history, not a separately executable policy.
- `content` arrays preserve nested order. Node `type` names describe structure:
  `section`, `group`, `article`, `heading` (with `level`), `paragraph`, `list`
  (with `ordered`), `list_item`, `code_block`, `table`, `table_caption`,
  `table_head`, `table_body`, `table_row`, `table_header`, `table_cell`.
- `id` contains a stable authored anchor wherever present. The DE/EN numbered
  rules and startup instructions have individual anchors. `language` retains
  explicit source language declarations; descendants inherit that language as
  in the page. Unlabelled content retains the source's lack of a declaration;
  the generator does not infer a translation or invent a scope.
- Leaf `text` contains the complete decoded wording. Prose whitespace follows
  HTML whitespace collapsing; `code_block.text` and `inline_code` preserve
  exact decoded code contents. `links` retains link text and absolute URLs,
  resolving relative references against the canonical page. Tables retain
  row/cell order and header `scope` values.

The document contains no invented priority, permission, status or executable
allow/deny logic. Existing statements about scope, authorization and current
versus historical facts remain part of their full original wording. Consumers
must read that wording and the referenced procedures. Unsupported new main
content elements fail generation rather than being silently dropped; extend
and test the semantic mapping when introducing such markup. This JSON covers
the main Rules page and preserves its links to supplemental Flight Rules;
it does not silently merge independently maintained linked documents.
