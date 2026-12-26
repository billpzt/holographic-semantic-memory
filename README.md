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
Use canonical token IDs, not aliases. Age and importance affect Fourier amplitude. Exact matches stay unweighted.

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

## Interactive field explorer

Create a self-contained example and open the resulting file in a browser.

```sh
python -m _memory visualize field-demo.html --demo
```

For a snapshot of your own saved records, use an ignored location instead.

```sh
python -m _memory visualize _memory/_agent/field-local.html
```

The file embeds reconstructed text, IDs, slots, semantic features and phase
vectors. Keep personal exports private. Demo mode uses the bundled shared
catalog and skips local agent overrides. No server, external assets or network
requests are required. Choose a new filename to refresh a snapshot. Existing
files are protected. Size grows with the number of distinct cues and IDs,
so consider `--dimensions 512` for smaller experiments.

* Choose a token or a role-specific cue. Compare the two reversed causal
  events with "Cause entity · fire" and "Effect entity · fire".
* Toggle events to remove their contribution to the field. Click a row to
  compare the decoded wave against that event. Drag retained bins down from
  4,096 to 1,024 to simulate losing the final three quarters of the field.
* Inspect individual bins for magnitude and phase. The spectrum summarizes
  peak magnitudes per display column. Muted bins are excluded from scoring.

The map groups retained complex coefficients into up to 32 contiguous sums.
Each sum weights one plane wave with a fixed direction and spatial frequency.
Intensity shows squared magnitude, phase shows angle, and interference shows
the real cross term of the projected decoded and reference waves. Colors are
relative to the current view. Scores use the ungrouped bins and the same
correlation as Python. The projection is illustrative, not an optical recording.

## Memory over time

Fourier recall weights each event before adding it to the field. The defaults
are experimental design choices. They have not been calibrated on human memory.

* **Decay.** A new event starts at strength 1. Each elapsed UTC day multiplies
  it by `2 ** (-1 / half_life)`. Half-life in days is `30 * (0.5 + importance)`,
  ranging from 15 to 45 days. Importance defaults to 0.5. The numerical floor
  is 1e-8. Age never deletes an event or changes exact recall.
* **Reinforcement.** Each explicit reinforcement adds 0.5 to the decayed
  strength, capped at 3 before consolidation. A separate JSON event under
  `_memory/_agent/reinforcements/` identifies the instance and its original
  creation timestamp. Back up these files with your instances. Repeated
  searches never trigger reinforcement.
* **Consolidation.** Two distinct records from one pattern that share at
  least two literal role/value pairs form a group. The engine merges pairs
  supported by exactly the same IDs and applies a single 1.25 multiplier per
  supported memory. Groups are derived at recall time and reversible. They
  are hypotheses supported by the listed IDs, not additional observations.
  Duplicating a record under a different ID counts as another observation.

```sh
python -m _memory ingest mem_002 pt_event_01 subject=tk_frog action=tk_sitting location=tk_pond descriptor_1=tk_green --importance 0.8
python -m _memory reinforce mem_002
python -m _memory consolidate
python -m _memory recall --token tk_water
python -m _memory recall --token tk_water --no-consolidation
```

Use `recall --as-of YYYY-MM-DD` to evaluate weights on a different date.
This uses the current catalog and current set of records, including any
created later with age clamped to zero. Later boosts are excluded. This is
a weight simulation, not a historical restore.

In the explorer, pick a memory, advance 30 days and reinforce it. Rewind to
see its earlier strength. The chart covers 180 days from export. Gold lines
mark simulated boosts. Switch consolidation off or uncheck a supporting
memory to compare the ranking. Reset discards simulated changes. Personal
snapshots include strength, age in days, half-life and reinforcement count,
but omit source metadata and the event log. Only the CLI saves boosts.

## Semantic abstraction and evidence

Run `python -m _memory visualize evidence.html --demo` to explore nine
example records without adding them to your catalog. Open **Known categories**. Of four frog sightings,
two are in a pond, one is in a lake and one is in a forest. The first three
support a shared category, water body. The forest remains visible alongside
the supporting records. Uncheck the lake. The hypothesis loses support
because only one distinct kind of water body remains. Select a record to
inspect the matching category cue in the interference view.

For your own records, use the following commands from the project root.

```sh
python -m _memory abstract
python -m _memory abstract --token tk_frog --min-support 3
python -m _memory abstract --output _memory/_agent/evidence.json
```

Each hypothesis fixes one observed role and token in one pattern, then
generalizes a different role through explicit `is_a` links. At least two
different descendant tokens and two distinct supporting memory IDs are
required. Generic entity, location, action, attribute and living-being
categories are skipped. The optional token filter matches the fixed token
or inferred category. A stable hypothesis ID depends on the pattern, roles
and tokens. Evidence can change without changing that ID.

* Support counts records whose target equals or descends from the category.
  Every supporting record includes a shortest type path.
* Coverage divides support by the number of records with a known target.
  Other recorded values count in the denominator. Missing values are listed
  separately. Coverage describes this sample, not a calibrated probability.
* The CLI report includes IDs, role assignments, current reconstructions,
  source labels and timestamps. Keep snapshots private. Choose a new filename
  to export again. The browser omits source labels and timestamps.
* Inference runs on demand. Hypotheses never become observations, influence
  their own evidence, or change the original records. Multiple IDs from a
  single source can represent correlated evidence. Reinforcement, simulated
  time and Fourier noise affect retrieval, never the evidence count.

## Autonomous concept formation

Open **New concepts** in a demo export. The catalog does not need a category
for subjects seen both sitting and swimming. The engine discovers this group
because the duck and the frog each appear with both actions in separate
events. Select a count to see its source IDs. Exclude the duck swimming in
the pond to withdraw the proposal, then restore it. **Recall concept** uses
the mean of the current members’ role cues to rank the entire Fourier field.
A high retrieval score alone never establishes membership.

For your own catalog run the following commands, substituting a returned
`tk_learned_...` ID for CONCEPT_ID.

```sh
python -m _memory concepts
python -m _memory concepts --token tk_frog --min-members 2
python -m _memory recall --concept CONCEPT_ID
python -m _memory propose CONCEPT_ID
```

The miner considers every ordered pair of distinct roles within a pattern.
For each pair of context values, it finds members recorded with **both**.
Two different members are required, so four distinct records are the
minimum. Different role directions can yield different proposals. Evidence
is classified as supporting, partial, other or missing. IDs identify the
pattern, roles and context pair and remain stable when membership changes.
Reinforcement, related terms and existing type links cannot supply evidence.

The CLI includes source labels and timestamps. Browser exports omit these.
The propose command saves a private Markdown review snapshot, including all
evidence, under `_memory/_agent/proposals/`. It refuses to overwrite an
existing snapshot. Saved proposals never enter the token catalog or feed
back into inference. Discovery and recall always recheck current observations.
A proposal groups observed behavior and can be coincidental. It does not
establish an inherent property of a member.

## Autonomous concept evaluation

Run `python -m _memory evaluate` for a concise JSON report. Filter with
`--decision retain`, `--decision monitor`, `--decision review` or
`--token tk_frog`. The full concepts report and newly saved proposals
include the same scores alongside the evidence. Filtering happens after
evaluation so hiding peers never makes a proposal appear less redundant.

The offline explorer recalculates the recommendation when evidence changes.
In **New concepts**, remove one frog sitting record. Held-out recovery falls
from 50% to 40%. Rehearsal and elapsed time do not change these counts.

* **Novelty** is selectivity within a pattern and ordered role pair. Subtract
  the fraction of distinct eligible tokens belonging to the group from one.
  Eligible records have both roles. This cannot measure novelty outside the catalog.
* **Adjusted p** uses a one-sided hypergeometric overlap test on distinct
  members of the two contexts, assuming independent uniform sets with fixed
  sizes. Apply Bonferroni correction across all observed context pairs for
  those roles in that pattern. This is an exploratory screen. Source bias,
  dependence and searching across patterns can invalidate wider conclusions.
* **Held-out recovery** counts supporting records whose member/context link
  remains observed after withholding that record, divided by support.
  Duplicate observations can inflate recovery. Future prediction is untested.
* **Redundancy** is the largest member-set Jaccard similarity to another
  proposal for the same pattern and roles. The report names the closest peer.

The experimental policy recommends review at redundancy of 80% or more.
Otherwise it recommends retention at novelty >= 20%, adjusted p <= 0.05
and recovery >= 50%. Remaining concepts are monitored. No recommendation
automatically saves, deletes, promotes or changes a memory.
