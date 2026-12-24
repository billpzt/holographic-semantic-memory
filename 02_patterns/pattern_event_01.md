---
id: pattern_event_01
type: event_pattern
description: "A living being performing an action in a location, with optional descriptors."
slots:
  - name: subject
    requires_token: token_living_being
  - name: descriptor_1
    requires_token: token_green
  - name: action
    requires_token: token_sitting
  - name: location
    requires_token: token_pond
template: "The {descriptor_1} {subject} was {action} in the {location}."
---
# Event Pattern: Being in a Location
Reconstructs an event memory by filling slots with compatible semantic tokens.
