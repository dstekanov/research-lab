# Offline replay

Use CPython 3.11.9, PyMuPDF 1.27.2.2 (fitz). From repository root set SOURCE to a directory with the two external files and pass the reviewed manifest separately. The [manifest](SOURCE-MANIFEST.json) gives URLs, sizes, licenses, publication and archive pins and individual code and data hashes. Download only for local review via curl -fLsS URL -o FILE using its two exact entries. Do not run the archive. A new ZIP hash requires manual comparison even if a revision label matches.

    b=research/adaptive-learning/experiments/br-004
    sh "$b/replay.sh" "$SOURCE"

Both analysis paths run in a temporary directory with verified inputs. Printed secondary rates use explicit transcription. A failed pin stops the replay. A2 and A3 are extracted directly on one path and independently transcribed on the other. [Comparison](compare.py) checks exact arithmetic and case counts. [Secondary evidence](secondary.json) checks the printed pairs, without reconstructing missing endpoints. No calls, installation, upstream imports or episode generation. To verify repository-only artifacts and Jia separately see [integration verification](../../reviews/2026-12-29/VERIFY.md).

## Source map and access attempts

On 2026-12-29 UTC the coordinator fetched the v1 [preprint](https://arxiv.org/abs/2611.07554) from the unversioned PDF endpoint. All 30 pages were parsed including references and qualitative appendices. Page 21 was also checked visually. §5 links to formation.py, terminal.py, sandbox.py, prompts.py and memtrap/harness/prompts.py. Tables A2–A3 map to safeguards.py, scoring.py and report.py. Fig.10 and B.3 map to impossiblebench.py and methods.py. The instance metadata reference upstream 061dc3d through cheating/README. No upstream environments used. [Commit](https://github.com/safety-research/memory-trap/commit/fde31c617f43f9801c4cc6ae33e7d88450f245cd) and [release listing](https://api.github.com/repos/safety-research/memory-trap/releases) were inspected alongside HEAD. No separate corrections identified in that bounded search.

Follow-up to [Scout](SCOUT.md). Zenodo 24106878 resolved to an unrelated costly-help study. 25454000 timed out again. The DataCite title and identifier retries timed out, the latter returning no JSON to parse. No identified alternate scored archive. This is a retrieval limit. To unblock, obtain a version-linked manifest of formation histories, arm rows, delivery, refusals and failed jobs. No substitution or newly generated data.
