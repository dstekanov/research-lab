# BR-002 · Source and evidence inventory

## Verified inputs

- [Parent source manifest](../br-001/ARTIFACTS.md) and [checker](../br-001/sources.py) at [e6132d8](https://github.com/dstekanov/research-lab/commit/e6132d861f8edda2027891296955a372c2cb8c96). The article XML, four author files and Dryad listing passed before the executor run on 2026-12-27 UTC. The [exclusion code](https://github.com/learning-memory-and-decision-lab/NassarBrucknerFrank_eLife_2019/blob/ed500ff28129c7d9a021fe167782bc07ebf7c23d/nassarBrucknerFrank2019_analysis.m#L311-L322) and [behavioral methods](https://elifesciences.org/articles/46975) motivated the question.
- [Dryad](https://doi.org/10.5061/dryad.570pf8n) file 154749, CC0-1.0 in the listing. Reused the previously verified [Zenodo copy](https://zenodo.org/records/5034463) of `cannonBehavData_forDryad.zip`, 1,337,958 bytes. MD5 `235fad11706c1b93c7a12b55fcde5757`. SHA-256 `62ab36d9dc0c223be0d7cfaf852c0559f77b172f9f8d7636cc022745f53187e6`. Archive integrity and all member CRCs passed. No EEG or individual records distributed.
- [Original participant model](../br-001/analyze.py) and [baseline](../br-001/results.json). The [executor](sensitivity.py) checks both files and the source checker by SHA-256 before loading. Its tests confirm identical selected design matrices and circular responses for A in every participant. The separate reviewer started from [BR-001 audit code](../br-001/audit.py) and the archive.

## Claim map

| Claim | Machine-readable record | Reproduction |
|---|---|---|
| Cohort and exclusions | [results.json](results.json) · counts, pairing_sha256 | [Load and verify](sensitivity.py) |
| Agreement with BR-001 | results.json · baseline_absolute_differences | [Pinned parent calculation](../br-001/analyze.py) |
| Interactions, context slopes, residuals and bounds | results.json · A, B and C entries, including fits and dispersion | [Two fits per selection](sensitivity.py) |
| Mean and interval, paired test, signs and influence | results.json · paired, including leave_one_out | [Decision rule](PLAN.md#decision-rule) |
| Conditional simulation uncertainty | results.json · controls.mean_differences, controls.exact_ci95, masks_sha256 | [Seed and ordering](PLAN.md#data-and-controls) |
| Independent comparisons | [audit.json](audit.json), [audit program](audit.py) | [Cross-check](verify.py) |
| Visual summaries | [Paired shift](shift.svg), [arms](estimates.svg), [control distribution](controls.svg), [report](report.html) | [Renderer](render.py) and [narrative template](template.html.in) |

The 100 C entries describe complete group refits. No individual coefficient, trial, filename roster or deletion bitmap is published. See [REPRODUCE.md](REPRODUCE.md) for commands and [SHA256SUMS](SHA256SUMS) for the reviewed inventory.

## Execution and verification history

The [protocol freeze](https://github.com/dstekanov/research-lab/commit/f95af519c7b2c45ddd264bcacf9242ef60a40c0d) preceded [implementation](https://github.com/dstekanov/research-lab/commit/c18208ebc2e303a1c50c9716c1b9ad3fbaede53e) and the [first executor result](https://github.com/dstekanov/research-lab/commit/fdd4f9a3c093607a0abcc38c0bd74def23b8a157). After reporting, a module-resolution check found that importing the executor first could cause callers to resolve the parent renderer and verifier. The sole maintenance change to the executor restores the Python module search path after loading the parent model. No estimation code changed.

On 2026-12-27 UTC, 20:04:12–20:04:33, a local rerun with that change used the same [E1 command](RESULTS.md#commands-and-pins) and a fresh ignored output path. It took 20.01 seconds wall time. The new file matched the original byte for byte, SHA-256 `29eac3833eb6134bf80c959fa61709faa2e1376763500d72707a9f18c0a043e9`. All 13 [numerical](test_sensitivity.py) and [package](test_package.py) checks passed with the archive, including reversed test module order. A local Chrome inspection covered the standalone report at 1220 × 910 and 390 × 840. The final layouts fit both viewport widths.

## Derived reviewer quantities

For percentages and maxima in the reviews, use the stored means and counts. No participant-level file is needed. Run in this directory.

```sh
python3 - <<'PY'
import json
r = json.load(open("results.json"))
a, b = r["A"], r["B"]
print("Percent eligible oddball rows excluded", 100*r["counts"]["after_oddball"]/r["counts"]["B"]["oddball"])
print("Percent of change from oddball slope", 100*(b["oddball"]["mean"]-a["oddball"]["mean"])/r["paired"]["mean"])
print("Percent higher circular loss", 100*(b["dispersion"]["restored"]/b["dispersion"]["other_oddball"]-1))
print("Maximum absolute C minus B", max(map(abs, r["controls"]["mean_differences"])))
PY
```

The [methods audit](AUDIT.md) reconciles the frozen blind report and executor results. Scientific assessment used a separate packet without the audit. The referee, ideas and strategy stages used fresh Codex sessions. Their public copies replace private links with the reviewed records. Access to private manifests is unnecessary to reproduce the scientific comparisons. These are AI reviews on one shared dataset.
