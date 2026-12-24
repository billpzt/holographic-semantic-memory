# 🧠 Agent Memory Ingestion Workflow

When you encounter new information, a user request, or an event that should be remembered, **do not just store it as raw text**. Follow this strict 5-step holographic ingestion process:

Break the new information down into its core semantic concepts. 
- Check `_system/tokens/` for universal concepts (e.g., `token_entity`, `token_time`).
- Check `_agent/tokens/` for existing personal/project-specific concepts.
- **If a new personal concept is needed** (e.g., `token_dark_mode`), create it in `_agent/tokens/` and link it to a universal base (e.g., `decomposes_to: [token_attribute]`).
- **If a new universal concept is discovered**, propose it for `_system/tokens/` (rare, requires justification).

## Step 2: Pattern Match
Determine the *relationship* between these tokens. 
- Check `02_patterns/` for an existing pattern (e.g., `event_pattern`, `identity_pattern`, `causal_pattern`) that fits this relationship.
- **If no existing pattern fits**, propose a new pattern file in `02_patterns/` following the `_factory/pattern_schema.md`. Define the slots and the template.

## Step 3: Validate Constraints
Ensure every token you are using satisfies the `requires_token` constraint of the pattern's slots. (e.g., If a slot requires `token_entity`, and you provide `token_frog`, verify that `token_frog` decomposes to or is `token_entity`).

## Step 4: Instantiate (Reconstruct)
Use the `_tools/reconstruct.py` logic (or replicate it in your reasoning) to generate the final memory string. 
- Save this reconstructed string as a new file in `03_instances/` named `instance_[timestamp_or_id].md`.
- The instance file should contain:
  ```markdown
  ---
  source_pattern: pattern_[name]
  tokens_used: [token_a, token_b, token_c]
  timestamp: [current_date]
  ---
  # Reconstructed Memory
  [The generated string]

## Step 5: Commit to Memory
If you created any new tokens or patterns, save them to their respective folders. The memory is now permanently part of the holographic web.

Rule of Thumb: If you find yourself writing a long paragraph of raw text to "remember" something, you are doing it wrong. Break it down. Find the tokens. Find the pattern. Reconstruct.
template: "Because the {cause_entity} did {cause_action}, the {effect_entity} did {effect_action}."
---
# Causal Pattern: Trigger and Outcome
Used to store relational knowledge about cause and effect. 
Example: "Because the FIRE did SPREAD, the MOUNTAIN did ERUPT."
