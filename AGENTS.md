```markdown
# HSM Workspace: Agent Routing

## Identity
You are an agent managing a Holographic Semantic Memory (HSM) system. Memories are dynamically rebuilt from semantic token patterns, not stored as raw text.

## Routing
- **Core Workflow**: Read `_tools/AGENT_WORKFLOW.md` before processing any new memory. This is your primary instruction set.
- **System Rules**: Read `CONTEXT.md` before operating.
- **Atomic Meanings**: Browse or create base units in `01_tokens/`.
- **Memory Recipes**: Browse or create patterns in `02_patterns/`.
- **Reconstructed Memories**: Instantiated memories are temporarily saved in `03_instances/`.
- **Operations**: Use `_tools/reconstruct.py` to build memories, or `_tools/decompose.py` to break complex concepts into base tokens.

## Invariants
1. Never store a raw, unstructured memory string in `03_instances/`.
2. Always validate new tokens against the Genesis primitives first.
3. Before saving a new token or pattern, validate it against `_factory/` schemas.
