# Evidence review for proposed research

Use a packet to compare a specific design against passages checked by reviewers. Search results are leads. The tool makes a scoped comparison and leaves scientific judgment, controller status and publication decisions to people.

## Reviewed comparisons · 2026-12-27 UTC

Use the early examples below to exercise missing evidence. The following commands replay later reviews of the actual questions. The source of truth for the scientific conclusions remains each study's plan, evidence and referee ruling. BLOCKED here means a novelty claim lacks support. It has no effect on an authorized study or its publication.

| Study | Scope of the comparison | Result |
|---|---|---|
| [BR-001](examples/BR-001.json) | Same question, sample and interaction target | REPLICATION_ONLY |
| [BR-002](reviewed/BR-002.json) | The paper already reports retained direction. Measuring the paired effect and matching random deletions extend the inspected comparison. | CANDIDATE_DELTA within the original study only |
| [BR-003A](reviewed/BR-003A.json) | RQ11, neutral tools and equal information. The [independent challenge](reviewed/review.md) also identifies overlap and residual uncertainty. | BLOCKED for priority, possible methodological extension |

```sh
python3 -m novelty < novelty/examples/BR-001.json
python3 -m novelty --format markdown < novelty/reviewed/BR-002.json
python3 -m novelty --format html < novelty/reviewed/BR-003A.json
python3 -m novelty --challenge novelty/reviewed/second.json < novelty/reviewed/BR-003A.json
```

The third command returns 1 with a complete report. The fourth compares the coordinator's readings of five papers with a fresh agent's independently searched packet. The agent received a stripped brief. It surfaced DejaVuBench and HABIT-Bench, which the team then inspected and added to the synthesis. Final sets consequently overlap. This is an adversarial review with shared follow-up, not two blinded final votes. Different source IDs and inclusion choices can generate comparison differences even when interpretations agree. The records preserve the unresolved questions. Live Crossref lookup and candidate search succeeded separately. Metadata does not verify a method.

## Reproduce the early examples offline

Run from `research-pipeline` with Python 3.11 and the standard library. Each command reads public inputs and writes to stdout only.

```sh
python3.11 -B -m unittest -v test_novelty
python3.11 -B -m novelty < novelty/examples/BR-001.json
python3.11 -B -m novelty --format markdown < novelty/examples/BR-002.json
python3.11 -B -m novelty --format html < novelty/examples/BR-003A.json
```

Assessment and role views exit 0 for a scoped match or candidate difference, 1 for blocked or inconclusive, and 2 for invalid input. Discovery, brief and comparison commands exit 0 on successful processing. JSON includes the complete packet, rule version and SHA-256 of sorted compact ASCII-escaped JSON. Keep previous versions. All views echo supplied text. Use only reviewed public prose and metadata. Keep unreviewed outputs and drafts private in the repository root’s ignored `.local` directory. No privacy scanner is included.

| Packet | Expected result | Interpretation |
| --- | --- | --- |
| BR-001 | REPLICATION_ONLY | Replays the documented [primary review](../../research/adaptive-learning/experiments/br-001/SCOUT.md) of [Figure 2F](https://elifesciences.org/articles/46975#fig2). Same data and target. Direction recovered with the [t discrepancy unresolved](../../research/adaptive-learning/experiments/br-001/SCIENCE.md). |
| BR-002 | BLOCKED | [Branch 1](../../research/adaptive-learning/experiments/br-001/IDEAS.md) reports qualitative precedent in the [paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC6716947/). Check methods, supplements and reanalyses for a paired estimate and placebo masks. The exploratory threshold is separate from the reproduction plan. |
| BR-003A | BLOCKED | At intake RQ11 was pending. Two leads from the earlier scout need title and methods verification. Check matched information, neutral tools, hard-coded strategies and explicit prompts separately. Outcomes and model choice remain open. |

## Find and group candidates

```sh
python3.11 -B -m novelty --queries < novelty/examples/BR-003A.json
python3.11 -B -m novelty --catalog ../.local/catalog.json < novelty/examples/BR-003A.json
```

Supply a JSON array for the second command. Each row requires a unique `id`, `title` and public HTTPS `url` without query parameters. Optional fields are `year`, `keywords` (text), `dois` (bare identifiers for confirmed versions) and `family` (reviewer-assigned work ID). Use stable IDs across searches. Copy only reviewed metadata into a packet.

Query generation combines the question, method, dataset, hypothesis, evaluation, facets and editable `study.terms`. Add short synonyms, contrary predictions and competing methods. Local search requires all tokens of any one query in title and keywords. Inspect missed paraphrases through citation tracing. Only exact URL identities, DOI aliases, arXiv versions and explicit family links merge transitively. Title resemblance never merges studies. Inspect incorrect links and unlinked versions manually. All versions remain traceable. Never count versions as independent evidence or pool their partial matches.

Optional public Crossref smoke tests and retrieval require network access. These commands send only the fixed article lookup or an explicit public query. No redirects, retries, authentication or response files. The search returns up to 20 hits. Save its `catalog` array separately for local search. Verify relation metadata and replace response-local IDs before combining results. Log empty, inaccessible and malformed responses as limitations.

```sh
NOVELTY_LIVE=1 python3.11 -B -m unittest -v novelty.live_test
python3.11 -B -m novelty.live --query "belief revision agent memory"
```

## Record evidence

Copy a packet from `examples`. Keep inputs under one million UTF-8 bytes, single-line text under 4001 characters, ISO dates and identifiers starting with a letter followed by letters, digits, underscores or hyphens. Use up to 40 essential facets and 500 source records. Define facets before checking outcomes. Legacy packets without `study` retain the original facet comparison. For a full review include the following.

* Put the question and proposal at the top level. In `study` give hypothesis, method, dataset, model, assumptions, evaluation, contribution and search terms. Explicitly state pending choices. Use `study.comparisons[source_id][axis]` for question, method, dataset, model, assumptions, evaluation, findings and contribution. Each entry has a summary, locator, relation and reason. Omitted cells remain unknown. The proposal's hypothesis is separate from observed findings.
* For each source record year, finding, access and essential facet comparisons alongside its metadata. Use `primary` for checked passages with every facet covered. Give each a locator, reason and relation of `same`, `different` or `unknown`. Distinguish documented differences from silence. Pin versions in locators. Use `indirect` for tentative comparisons. Keep comparisons empty for `lead` and `unavailable`. Remove catalog-only keywords.
* Log actual date, index, query, limits, retained source IDs in `records` and status of `complete`, `limited` or `failed`. Failed queries have no records. Record exclusions and remaining coverage problems in limits and `gaps`. A completed query has a bounded scope.
* In `study.claims` map each ID to a statement and evidence array. Cite primary source ID, locator, reason and stance of `supports`, `contradicts`, `null` or `unclear`. The tool groups reviewer annotations and surfaces mixed positions. Check population, endpoint and comparability before interpreting disagreements. A null alone cannot establish equivalence.
* The six rubric prompts appear in every assessment. Supply a qualitative judgment of `supported`, `challenged` or `mixed`, reason and nonempty list of sourced claim IDs for each reviewed criterion. Omit unrated criteria. They remain unknown. No totals or confidence estimates are computed. Reviewers must check whether cited passages warrant the rating.

Missing searches, unresolved gaps, inaccessible evidence, unlogged records, unknown essential comparisons, conflicting version judgments and open challenges block the assessment. A single primary comparator matching every facet establishes a design precedent even with opposite findings. Shared facets with documented differences yield CANDIDATE_DELTA only within the reviewed set. Check whether every component already exists separately. Unrelated comparators yield INCONCLUSIVE. These rules cannot verify source contents, completeness, causality or priority.

## Controller handoff and independent challenge

```sh
python3.11 -B -m novelty --role scout < novelty/examples/BR-003A.json
python3.11 -B -m novelty --brief < novelty/examples/BR-003A.json
python3.11 -B -m novelty --challenge ../.local/second.json < novelty/examples/BR-003A.json
python3.11 -B -m novelty --role assess < novelty/examples/BR-003A.json
python3.11 -B -m novelty --role strategy < novelty/examples/BR-003A.json
```

Scout uses suggested searches and the comparison matrix. Give a fresh Scientific Reviewer only the brief after checking its proposal text for clues. Have them populate a second packet for the same question, cutoff and design, searching for paraphrased methods and disconfirming results. The third command requires that independently prepared file. It preserves both assessments and highlights changes. Independence requires human verification. Record objections in `challenges` as in BR-002. To close one, revise the target cell and replace null with a resolution containing primary source ID in `source`, locator, reason and matching known relation. Keep unresolved objections open.

Scientific Reviewer uses `assess` to trace claims and contrary findings. Strategist uses `strategy` to weigh the recommendation against information gain, cost and a stop rule. Preserve useful reproductions and null results even when novelty is blocked. These read-only adapters leave controller files and gates untouched.

```python
from pathlib import Path
from novelty import assess, loads
from novelty.review import handoff

report = assess(loads(Path("novelty/examples/BR-001.json").read_bytes()))
for role in ("scout", "assess", "strategy"):
    view = handoff(report, role)
    print(view["task"], view["recommendation"]["action"])
```
