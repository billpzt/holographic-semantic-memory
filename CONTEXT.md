# System Context: Holographic Semantic Memory

## Purpose
To implement an agentic memory system where memory is reconstructive, compositional, and space-efficient, mimicking human holonomic memory.

## Process
1. **Encounter**: Agent experiences a new concept or event.
2. **Tokenize**: Break the experience into the smallest possible semantic tokens. Complex tokens (e.g., `VOLCANO`) must be decomposed (`FIRE` + `MOUNTAIN`).
3. **Pattern Match**: Find an existing pattern in `02_patterns/` that fits the relationship. If none exists, create a new pattern recipe.
4. **Reconstruct**: When recalling, load the pattern, fill slots with token IDs, and generate the memory text dynamically.

## Check
Before committing a new token or pattern, run `_tools/reconstruct.py` to ensure the template renders correctly and all slot constraints are satisfied.
