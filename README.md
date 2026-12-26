# Holographic Semantic Memory

A local memory module for AI agents. Each event is a Markdown file with named
roles. The same files support two ways to recall events. Exact search checks
the recorded facts. Fourier search ranks candidates using partial cues and
explicit semantic links.

## Try it

Use Python 3.10+ from the directory containing `_memory/`. For a drop-in
installation copy that directory, install the dependencies and add
`_memory/_agent/` to the host project's .gitignore before saving memories.
Link the host's AGENTS.md to [_memory/MEMORY_AGENTS.md](_memory/MEMORY_AGENTS.md).

```sh
python -m pip install -r requirements.txt
python -m _memory validate
python _memory/_tools/reconstruct.py
python _memory/_tools/decompose.py tk_volcano
python -m _memory ingest mem_001 pt_event_01 subject=tk_frog action=tk_sitting location=tk_pond --source observation
python -m _memory recall --exact location=tk_pond
python -m _memory recall --token tk_water --limit 1
python -m _memory recall subject=tk_frog location=tk_pond --bins 1024
python -m _memory rebuild --dimensions 4096
```

The first ingest saves "The FROG was SITTING in the POND." Add
`descriptor_1=tk_green` to record its color. Existing IDs are protected.
Water can retrieve this event through an association even though water
doesn't appear in the sentence. Try `recall --exact --token tk_water` to
see the difference. Use `python -m _memory --root PATH ...` for another catalog.

## How retrieval works

1. Resolve local definitions before shared ones. Check the catalog, named slots
   and required types, then render the current templates.
2. Index each token both by itself and together with its role. Each role/value
   pair has a distinct phase signature. An actor and a target can trade places
   without producing the same set of role cues.
3. Add direct weighted associations and inherited types/components (0.6 per
   step). Keep the strongest weight per cue. These are retrieval hints only.
4. Generate a deterministic unit complex vector P for each label. For event e,
   add `P(event:e) * sum(weight * P(cue))` to one shared frequency-domain field.
   Multiply by the conjugate of the weighted query and correlate with each
   candidate ID. Normalize by retained bins and total absolute query weight.
   The numerical tests verify this against the difference of two inverse-FFT
   interference intensities. See [Plate's HRR paper](https://pubmed.ncbi.nlm.nih.gov/18263348/).

**Scores are rankings, not probabilities.** A query can return unrelated
candidates even if nothing matches. Use `--exact` for strict conjunctions and
verify named slots before acting. There is no learned language model here.
Use canonical token IDs, not aliases. Metadata does not affect ranking.

The private NPZ cache is rebuilt on changes to indexed features, IDs or width.
It can be deleted and regenerated from Markdown. Both contain private data.
The CLI reads all records and scores each ID in O(events × dimensions) time.
Noise grows with field load. No speed or compression advantage is assumed.

## Verification

```sh
python -m unittest discover -s tests -v
python -m _memory._tools.benchmark
```

The deterministic experiment measures top-one retrieval for synthetic unique
cues at full width and with only the first quarter of the bins retained.
It measures interference under load, not natural-language comprehension.

See the [workflow](_memory/_tools/AGENT_WORKFLOW.md) and [schemas](_memory/_factory/).
The folder-based design draws on [ICM](https://github.com/RinDig/icm-architect).
