---
id: pt_event_01
type: event_pattern
description: "A living being performing an action in a location, with optional descriptors."
slots:
  - name: subject
    requires_token: tk_living_being
  - name: descriptor_1
    requires_token: tk_attribute
    optional: true
    prefix_space: true
  - name: action
    requires_token: tk_action
  - name: location
    requires_token: tk_location
template: "The {descriptor_1}{subject} was {action} in the {location}."
---
# Event Pattern: Being in a Location
Reconstructs an event memory by filling slots with compatible semantic tokens.
