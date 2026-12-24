```markdown
---
id: pattern_causal_01
type: causal_pattern
description: "Links a triggering event or state to a resulting event or state."
slots:
  - name: cause_entity
    requires_token: tk_entity
  - name: cause_action
    requires_token: tk_action
  - name: effect_entity
    requires_token: tk_entity
  - name: effect_action
    requires_token: tk_action
template: "Because the {cause_entity} did {cause_action}, the {effect_entity} did {effect_action}."
---
# Causal Pattern: Trigger and Outcome
Used to store relational knowledge about cause and effect. 
Example: "Because the FIRE did SPREAD, the MOUNTAIN did ERUPT."
