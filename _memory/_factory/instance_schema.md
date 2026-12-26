# Memory Instance Schema

An instance is a Markdown file in `_memory/_agent/instances/` with a filename
matching its `mem_*` ID. The YAML frontmatter is the authoritative record;
the body is a readable reconstruction and is regenerated when loaded.

```markdown
---
id: mem_example_01
source_pattern: pt_identity_01
slots:
  entity: tk_frog
  primary_descriptor: tk_green
  category: tk_living_being
metadata:
  timestamp: "2026-12-26T12:00:00Z"
  source: "observation"
  confidence: 0.9
  importance: 0.7
---
# Reconstructed Memory
The FROG is a GREEN LIVING BEING.
```

`id` must match `mem_[A-Za-z0-9][A-Za-z0-9_-]*`; instance creation refuses to
overwrite an existing ID. `source_pattern` names a readable system or agent
pattern. `slots` maps declared pattern slot names to `tk_*` token IDs. Slots
may be omitted only when marked optional; unknown
slot names are invalid. Metadata requires an ISO timestamp string, a non-empty
source string, and numeric confidence and importance values from 0 to 1.

Legacy `tokens_used` mappings keyed by slot name can be loaded. A flat list
cannot reliably preserve the slot-to-token relationship and must be migrated
to a named `slots` mapping. The reconstructed body is not used as source data.
