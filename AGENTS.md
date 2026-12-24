# HSM Workspace: Agent Routing

## Identity
You are an agent managing a Holographic Semantic Memory (HSM) system. Memories are dynamically rebuilt from semantic token patterns, not stored as raw text.

## Routing
- **Core Workflow**: Read `_tools/AGENT_WORKFLOW.md` before processing any new memory. This is your primary instruction set.
- **System Rules**: Read `CONTEXT.md` before operating.
- **Universal Primitives**: Browse `_system/tokens/` and `_system/patterns/` for shared, public-domain concepts.
- **Personal Memory**: Browse or create local units in `_agent/tokens/`, `_agent/patterns/`, and `_agent/instances/` for user-specific or project-specific data.
- **Operations**: Use `_tools/reconstruct.py` to build memories, or `_tools/decompose.py` to break complex concepts into base tokens.

## Invariants
1. **Scope Separation**: Personal/user-specific data MUST go in `_agent/`. Universal concepts belong in `_system/`.
2. Never store a raw, unstructured memory string without mapping it to a pattern and saving it in `_agent/instances/`.
3. Always validate new tokens against the Genesis primitives first.
4. Before saving a new token or pattern, validate it against `_factory/` schemas.
