import os
from pathlib import Path

# Define the directory structure
dirs = [
    "_factory",
    "_tools",
    "01_tokens",
    "02_patterns",
    "03_instances"
]

# Create directories
for d in dirs:
    Path(d).mkdir(parents=True, exist_ok=True)

# Define file contents
files = {
    "README.md": """# 🧠 Holographic Semantic Memory (HSM)

An agentic memory system inspired by the holonomic brain theory, where memories are not stored as monolithic text, but as **reconstructive patterns of atomic semantic tokens**.

## 🌌 Core Philosophy
Inspired by neuroscientist Karl Pribram, Michael Talbot's *The Holographic Universe*, and compositional linguistics, this system treats memory like a hologram: **the part contains the whole**. 

- **Semantic Tokenization**: Memories are broken down into the least reducible units of meaning (e.g., `GREEN`, `WATER`, `LIVING_BEING`).
- **Memory as Recipe (MadLibs)**: We don't store "The big green frog sat in the pond." We store a *Pattern* (Event) and fill its slots with *Tokens*. This saves space and allows infinite recombination.
- **Conceptual Alchemy**: Complex concepts (e.g., `FROG`) are dynamically decomposed into base elements (`GREEN` + `AMPHIBIAN` + `WATER`). Querying a base element "resonates" and reconstructs all memories containing it.
- **Reconstructive Recall**: Just like human memory, the memory string is dynamically rebuilt every time it is accessed, allowing for natural degradation, generalization, or updating of facts.

## 🏗️ Architecture (ICM)
This project follows the **Interpretable Context Methodology (ICM)**. The folder structure *is* the agent architecture. No complex databases are required—just plain Markdown, YAML, and lightweight Python.

## 🚀 How to Use
1. Browse `01_tokens/` to see the atomic building blocks of the agent's knowledge.
2. Browse `02_patterns/` to see the "MadLibs" templates that define how tokens relate.
3. Run `python _tools/reconstruct.py` to see how a memory is dynamically built from its parts.

## 🧪 Quick Test
