# BR-001 · Source manifest

Checked 2026-12-25 UTC. [sources.py](sources.py) contains full SHA-256 pins for the article and four primary MATLAB files. Run from the repository root.

```sh
python3 research/adaptive-learning/experiments/br-001/sources.py --metadata-only
python3 research/adaptive-learning/experiments/br-001/sources.py --download
```

The first command retrieves public text and metadata into .local/sources and validates the DOI, figure, file hashes and archive listing. The second retrieves only the original behavioral ZIP from [Zenodo 5034463](https://zenodo.org/records/5034463) if missing. The default is setup-local/ with an optional --archive override. It checks size, Dryad's legacy MD5 and ZIP integrity, then prints SHA-256. No trial is analyzed by either command.

| Source | Pin and access |
|---|---|
| [eLife article](https://doi.org/10.7554/eLife.46975) | [Publisher XML v2](https://raw.githubusercontent.com/elifesciences/elife-article-xml/master/articles/elife-46975-v2.xml), SHA-256 `81013f183e820c6d9345fc23ce50bca58cb3775c18cdf95dc8a1de3dee5b8584`. The article page showed a client challenge. XML and PMC text were available. |
| [Authors' MATLAB repository](https://github.com/learning-memory-and-decision-lab/NassarBrucknerFrank_eLife_2019/tree/ed500ff28129c7d9a021fe167782bc07ebf7c23d) | Commit `ed500ff28129c7d9a021fe167782bc07ebf7c23d`, GPL-3.0. Read locally. The repository README names a different main script. See the source review for the actual path. |
| [Dryad](https://doi.org/10.5061/dryad.570pf8n) | Dataset version 2, [listing 43267](https://datadryad.org/api/v2/versions/43267/files?per_page=100), file version 32440, [file 154749](https://datadryad.org/api/v2/files/154749). Dataset metadata lists CC0-1.0. |
| Behavioral ZIP | `cannonBehavData_forDryad.zip`, 1,337,958 bytes, MD5 `235fad11706c1b93c7a12b55fcde5757` per Dryad. Verified against Dryad and Zenodo. SHA-256 `62ab36d9dc0c223be0d7cfaf852c0559f77b172f9f8d7636cc022745f53187e6` independently obtained with shasum and Python. |

The anonymous API download returned HTTP 401. The individual file stream returned HTTP 403. The [laboratory resource page](https://sites.brown.edu/mattlab/resources/) referred back to Dryad. Selecting the individual ZIP in a browser opened login. No EEG data files were requested from Dryad. The second attempt used the [public Zenodo mirror](https://zenodo.org/records/5034463/files/cannonBehavData_forDryad.zip?download=1). Its API confirmed the original Dryad DOI, CC0 designation and matching digest. All member CRC checks and the 39-record schema check passed. Do not put credentials or raw data in Git.

## Evidence inventory

| Record | Inspect |
|---|---|
| [Plan](PLAN.md) and [scout](SCOUT.md) | Prespecified methods, comparators, exclusions and code locators |
| [Source checker](sources.py) and [environment](requirements.txt) | Input pins, mirror retrieval and exact library versions |
| [Primary code](analyze.py) and [output](results.json) | counts, bounds, estimates, comparison and fixed_interaction |
| [Independent code](audit.py) and [output](audit.json) | counts, primary coefficient statistics and fit diagnostics |
| [Checks](verify.py) and [tests](test_analysis.py) | Audit tolerances, saved results and numerical identities |
| [Report](report.html), [template](template.html.in) and [renderer](render.py) | Self-contained HTML, [six slopes](coefficients.svg) and [conditional effects](contexts.svg) |
| [Review trail](README.md#review-trail) and [log](../../log.md) | Separate review decisions, chronology and links to proposals |

The behavioral source code is an independent Python implementation of the model described in the publication and public MATLAB repository. No original MATLAB files or raw records are redistributed. Use [SHA256SUMS](SHA256SUMS) to check the analysis files and reviewed outputs from this directory with `shasum -a 256 -c SHA256SUMS`.
