# 🧠 Holographic Semantic Memory (HSM)

An agentic memory system inspired by the holonomic brain theory, where memories are not stored as monolithic text, but as **reconstructive patterns of atomic semantic tokens**.

## 🌌 Core Philosophy
Inspired by neuroscientist Karl Pribram, Michael Talbot's *The Holographic Universe*, and compositional linguistics, and integrating Jake Van Clief's Interpretable Context Methodology (ICM) this system treats memory like a hologram: **the part contains the whole**. 

- **Semantic Tokenization**: Memories are broken down into the least reducible units of meaning (e.g., `GREEN`, `WATER`, `LIVING_BEING`).
- **Memory as Recipe (MadLibs)**: We don't store "The big green frog sat in the pond." We store a *Pattern* (Event) and fill its slots with *Tokens*. This saves space and allows infinite recombination.
- **Conceptual Alchemy**: Complex concepts (e.g., `FROG`) are dynamically decomposed into base elements (`GREEN` + `AMPHIBIAN` + `WATER`). Querying a base element "resonates" and reconstructs all memories containing it.
- **Reconstructive Recall**: Just like human memory, the memory string is dynamically rebuilt every time it is accessed, allowing for natural degradation, generalization, or updating of facts.

## 🏗️ Architecture (ICM)
This project follows the **Interpretable Context Methodology (ICM)**. The folder structure *is* the agent architecture. No complex databases are required—just plain Markdown, YAML, and lightweight Python.

```text
holographic-semantic-memory/
├── README.md                 # You are here
├── AGENTS.md                 # [Catalog] Root routing file for AI agents
├── CONTEXT.md                # [Contract] System-wide rules and processes
├── _factory/                 # [Factory] Stable schemas for tokens and patterns
├── _tools/                   # [Tools] Python scripts for reconstruction/decomposition
├── 01_tokens/                # [Shelf] Atomic semantic units (base and composite)
├── 02_patterns/              # [Shelf] Memory recipes (Identity, Event, Comparison)
└── 03_instances/             # [Product] Dynamically reconstructed memory instances

🚀 How to Use

For Humans
Browse 01_tokens/ to see the atomic building blocks of the agent's knowledge.
Browse 02_patterns/ to see the "MadLibs" templates that define how tokens relate.
Run python _tools/reconstruct.py to see how a memory is dynamically built from its parts.

For AI Agents
Read AGENTS.md first. It contains all routing and invariants.
When encountering new information, decompose it into base tokens.
Match the relationship to an existing pattern in 02_patterns/, or propose a new one.
Never store raw, unstructured text in 03_instances/. Always use the pattern + token system.

🧪 Quick Test
python _tools/reconstruct.py

Licensed under MIT. Inspired by the holonomic brain theory and compositional semantics.
