---
id: pt_causal_01
type: causal_pattern
description: "Links a triggering event to a resulting event."
slots:
  - name: cause_entity
    requires_token: tk_entity
  - name: cause_action
    requires_token: tk_action
  - name: effect_entity
    requires_token: tk_entity
  - name: effect_action
    requires_token: tk_action
template: "Because the {cause_entity} was {cause_action}, the {effect_entity} was {effect_action}."
---
# Causal Pattern: Trigger and Outcome
Example: “Because the FIRE was SPREADING, the MOUNTAIN was ERUPTING.”
