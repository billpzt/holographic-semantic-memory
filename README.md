# 🧠 Holographic Semantic Memory (HSM)

A **modular, drop-in memory subsystem** for agentic AI, inspired by the holonomic brain theory. Memories are not stored as monolithic text, but as **reconstructive patterns of atomic semantic tokens**.

## 🌌 Core Philosophy
Inspired by neuroscientist Karl Pribram, Michael Talbot's *The Holographic Universe*, and compositional linguistics, this system treats memory like a hologram: **the part contains the whole**. 

- **Semantic Tokenization**: Memories are broken down into the least reducible units of meaning (e.g., `GREEN`, `WATER`, `LIVING_BEING`).
- **Memory as Recipe (MadLibs)**: We don't store "The big green frog sat in the pond." We store a *Pattern* (Event) and fill its slots with *Tokens*. This saves space and allows infinite recombination.
- **Conceptual Alchemy**: Complex concepts (e.g., `FROG`) are dynamically decomposed into base elements (`GREEN` + `AMPHIBIAN` + `WATER`). Querying a base element "resonates" and reconstructs all memories containing it.
- **Reconstructive Recall**: Just like human memory, the memory string is dynamically rebuilt every time it is accessed, allowing for natural degradation, generalization, or updating of facts.

## 🏗️ Architectural Foundation: ICM
This project structure is inspired upon the **Interpretable Context Methodology (ICM)** by Jake Van Clief & McDermott. 

ICM replaces complex orchestration code with plain folder structure: numbered folders carry sequencing, hierarchy carries context scoping, and plain markdown files carry state. One agent, reading the right files at the right moment, does the work of a multi-agent framework.

- **Learn more about ICM**: [https://github.com/RinDig/icm-architect](https://github.com/RinDig/icm-architect)
- **Why it matters here**: By using ICM, this memory system requires no complex databases. The `_memory/` folder structure *is* the agent architecture. An LLM can natively read, write, and navigate this system using standard file operations.

## 📂 Module Structure
This is a **drop-in memory module** that can be integrated into any project's folder structure. The entire memory system lives in the `_memory/` folder.

```text
my-project/
├── src/                          # Your project code
├── docs/                         # Your project docs
├── _memory/                      # 🧠 The HSM memory subsystem
│   ├── _system/                  # Universal primitives (shared, open-source)
│   ├── _agent/                   # Project-specific memory (private, local)
│   ├── _factory/                 # Schemas for validation (token_schema, pattern_schema)
│   ├── _tools/                   # Scripts and AGENT_WORKFLOW.md
│   ├── MEMORY_AGENTS.md          # Memory agent routing and invariants
│   └── MEMORY_CONTEXT.md         # Memory philosophy and process
└── AGENTS.md                     # Your project's main agent routing (references _memory/)

🚀 Installation & Usage

Add HSM to Your Project

1. Copy the _memory/ folder into your project root.
2. Update your project's root AGENTS.md to reference _memory/MEMORY_AGENTS.md.
3. Start building memories: Instruct your agent to follow the workflow in _memory/_tools/AGENT_WORKFLOW.md to create tokens, patterns, and instances in the _memory/_agent/ directory.

For Developers

If you want to contribute to the universal primitives or improve the engine:

1. Clone this repository.
2. Work within the _memory/ folder.
3. Submit a pull request to expand the _system/ genesis primitives.

🧪 Quick Test

Verify the reconstruction engine is working by running:

python _memory/_tools/reconstruct.py

(Expected output: 🧠 RECONSTRUCTED MEMORY: The GREEN FROG was SITTING in the POND.)

Licensed under MIT. Inspired by the holonomic brain theory, compositional semantics, and the Interpretable Context Methodology (ICM).
