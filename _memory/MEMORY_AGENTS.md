# Memory routing

Read [MEMORY_CONTEXT.md](MEMORY_CONTEXT.md) and the
[workflow](_tools/AGENT_WORKFLOW.md) before adding memories.
Keep private definitions, instances and indexes under `_agent/`.
Shared definitions live under `_system/`. Validate new records against
`_factory/` and run `python -m _memory validate` from the project root.
Treat associative results as suggestions and verify the named slots.
