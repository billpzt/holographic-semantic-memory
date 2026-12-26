---
id: tk_frog
type: semantic_token
is_base: true
decomposes_to: []
is_a: [tk_amphibian]
associated_with:
  - {token: tk_water, weight: 0.8}
aliases: [frog]
---
# Token schema

Use a matching tk_* filename. Base means no decomposition. For composites,
set is_base to false and list components. Types and components must form
acyclic hierarchies. Associations have weights from 0 to 1 and do not grant
type membership. Use token IDs in queries.
