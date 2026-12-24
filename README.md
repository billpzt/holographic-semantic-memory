# 🧠 Holographic Semantic Memory (HSM)

A **modular, drop-in memory subsystem** for agentic AI, inspired by the holonomic brain theory. Memories are not stored as monolithic text, but as **reconstructive patterns of atomic semantic tokens**.

## 🌌 Core Philosophy
Inspired by neuroscientist Karl Pribram, Michael Talbot's *The Holographic Universe*, and compositional linguistics, this system treats memory like a hologram: **the part contains the whole**. 

- **Semantic Tokenization**: Memories are broken down into the least reducible units of meaning (e.g., `GREEN`, `WATER`, `LIVING_BEING`).
- **Memory as Recipe (MadLibs)**: We don't store "The big green frog sat in the pond." We store a *Pattern* (Event) and fill its slots with *Tokens*. This saves space and allows infinite recombination.
- **Conceptual Alchemy**: Complex concepts (e.g., `FROG`) are dynamically decomposed into base elements (`GREEN` + `AMPHIBIAN` + `WATER`). Querying a base element "resonates" and reconstructs all memories containing it.
- **Reconstructive Recall**: Just like human memory, the memory string is dynamically rebuilt every time it is accessed, allowing for natural degradation, generalization, or updating of facts.

## 🏗️ Architecture
This is a **drop-in memory module** that can be integrated into any project's folder structure. The entire memory system lives in the `_memory/` folder.

```text
my-project/
├── src/                          # Your project code
├── docs/                         # Your project docs
├── _memory/                      # 🧠 The HSM memory subsystem
│   ├── _system/                  # Universal primitives (shared)
│   ├── _agent/                   # Project-specific memory (private)
│   ├── _factory/                 # Schemas for validation
│   ├── _tools/                   # Scripts and workflow
│   ├── MEMORY_AGENTS.md          # Memory agent routing
│   └── MEMORY_CONTEXT.md         # Memory philosophy
└── AGENTS.md                     # Your project's main agent routing

🚀 Installation

Add HSM to Your Project

1. Copy the _memory/ folder into your project root.
2. Update your project's AGENTS.md to reference _memory/MEMORY_AGENTS.md.
3. Start building memories in _memory/_agent/.

🧪 Quick Test

python _memory/_tools/reconstruct.py

Licensed under MIT. Inspired by the holonomic brain theory and compositional semantics.
