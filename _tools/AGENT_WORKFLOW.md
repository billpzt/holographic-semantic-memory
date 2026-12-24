# 🧠 Agent Memory Ingestion Workflow

When you encounter new information, a user request, or an event that should be remembered, **do not just store it as raw text**. Follow this strict 5-step holographic ingestion process:

## Step 1: Tokenize (Decompose)
Break the new information down into its core semantic concepts. 
- Check `_system/tokens/` for universal concepts (e.g., `tk_entity`, `tk_time`).
- Check `_agent/tokens/` for existing personal/project-specific concepts.
- **If a new personal concept is needed** (e.g., `tk_dark_mode`), create it in `_agent/tokens/` and link it to a universal base (e.g., `decomposes_to: [tk_attribute]`).
- **If a new universal concept is discovered**, propose it for `_system/tokens/` (rare, requires justification).

## Step 2: Pattern Match
Determine the *relationship* between these tokens. 
- Check `_system/patterns/` and `_agent/patterns/` for an existing pattern.
- **If no existing pattern fits**, propose a new pattern file in `_agent/patterns/` following the `_factory/pattern_schema.md`.

## Step 3: Validate Constraints
Ensure every token you are using satisfies the `requires_token` constraint of the pattern's slots. 

## Step 4: Instantiate (Reconstruct)
Generate the final memory string. Save this reconstructed string as a new file in `_agent/instances/` named `instance_[timestamp_or_id].md`.
The instance file MUST contain:
  ```markdown
  ---
  source_pattern: pattern_[name]
  tokens_used: [tk_a, tk_b, tk_c]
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
