---
id: pt_example_01
type: event_pattern
slots:
  - name: subject
    requires_token: tk_entity
  - name: action
    requires_token: tk_action
template: "The {subject} was {action}."
---
# Pattern schema

Use a matching pt_* filename. Each named slot requires a known token type.
Use plain named placeholders matching the slots. See pt_event_01 for
an optional descriptor. Required slots must always be provided.
