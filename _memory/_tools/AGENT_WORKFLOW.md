# Memory workflow

Run commands from the directory containing `_memory/`.

1. Inspect `_system/tokens` and `_agent/tokens`. Use existing IDs or define
   private tokens following [token_schema.md](../_factory/token_schema.md).
2. Choose a pattern from `_system/patterns` or `_agent/patterns`. See
   [pattern_schema.md](../_factory/pattern_schema.md). Check required roles.
3. Run `python -m _memory validate`. Resolve missing references and cycles.
4. Save the observed roles with a unique ID. For example,
   `python -m _memory ingest mem_001 pt_event_01 subject=tk_frog action=tk_sitting location=tk_pond`.
   See [instance_schema.md](../_factory/instance_schema.md). For older records,
   use matching mem_* filenames and IDs, name each role explicitly and retain
   the original timestamp. Never infer role order from an unordered list.
5. Check `python -m _memory recall --exact subject=tk_frog`. Broaden discovery
   with `python -m _memory recall --token tk_water`. Inspect the actual slots
   and source before reusing a result. Never promote associations to facts.
