# Fixture pipeline recipes

Run a recipe from the repository root after installing the project dependencies.

```sh
python -m etl_wore --spec examples/recipes/active-contacts.yaml
```

Each recipe reads a bundled fixture and appends JSON Lines to `output/recipes/<recipe>.jsonl`. The counts below are for one run. To validate a spec without appending rows, add `--dry-run`.

| Recipe | Purpose | Rows per run |
| --- | --- | ---: |
| [active-contacts](active-contacts.yaml) | Build a deduplicated mailing list for active accounts | 2 |
| [pending-review](pending-review.yaml) | Export pending accounts for signup review | 1 |
| [signup-cohorts](signup-cohorts.yaml) | Assign each signup to its calendar month | 4 |
| [email-domains](email-domains.yaml) | Build a distinct email domain inventory | 1 |
| [masked-support-export](masked-support-export.yaml) | Prepare a support export with masked email addresses | 4 |
| [account-status-flags](account-status-flags.yaml) | Convert account status labels into boolean flags | 4 |
| [order-minor-units](order-minor-units.yaml) | Convert the fixture USD and EUR amounts into integer cents | 3 |
| [currency-inventory](currency-inventory.yaml) | List distinct currencies in first-seen order | 2 |
| [eur-ledger](eur-ledger.yaml) | Export EUR order lines with ledger column names | 1 |
| [nested-order-events](nested-order-events.yaml) | Build nested order events for a downstream consumer | 3 |
| [customer-order-index](customer-order-index.yaml) | Build a customer-to-order lookup feed | 3 |
| [clean-display-names](clean-display-names.yaml) | Normalize Unicode, HTML entities and whitespace in display names | 1 |
| [tag-catalog](tag-catalog.yaml) | Produce sorted distinct non-null tags per record | 1 |
| [decoded-messages](decoded-messages.yaml) | Decode Base64 messages while retaining their reference | 1 |
| [reference-ids](reference-ids.yaml) | Extract and type numeric identifiers from source references | 1 |
| [decoded-components](decoded-components.yaml) | Decode URL components while preserving literal plus signs | 1 |
| [active-state-import](active-state-import.yaml) | Convert padded textual state flags to booleans | 1 |
| [tag-counts](tag-counts.yaml) | Count distinct usable tags per source record | 1 |
