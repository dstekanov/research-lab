# Queue inspection and compatibility

On 2026-12-25 UTC the supplied ZIP had SHA-256 `e77f64c82a8ca517e57d682a959fc94eb954eec1d21404fbe568c12444c4836e`. All five original offline tests passed under Python 3.11.9 before edits. Their fake CLI tests state transitions, failure recovery, integrity, manual blocking and referee gating.

The controller seeds threads from a topic, prepares each role from Markdown and selected prior records, accepts a report with artifacts, then records a numbered snapshot via directory rename. Only the CLI driver calls an external executable. Export collects private drafts. Manual and CLI submissions share the same validator.

| Finding | Change and check |
|---|---|
| The last event had no successor to detect a metadata edit | Each new event has its own digest. Editing next on the head fails status. |
| A modified prefix could be accepted with a valid prompt suffix | Reconstruct and compare the entire prompt before execution and submission. |
| Loose section parsing accepted duplicate headings or content attached to a mention | Parse complete heading lines and validate each required section once. |
| A linked artifact directory could point outside the workspace | Reject linked roots and descendants before reading and copying evidence. |
| A blocked executor narrative could reach the auditor | Omit blocked execution records and expose only successful execution artifacts. |
| Partial logs could be confused with a new run | Refuse to reuse the workspace. Close log files and preserve malformed attempts as blocked. |
| CLI selection depended on PATH and user configuration | Support explicit executable and model, request ChatGPT login, clear API overrides and test the command shape. |

## Live compatibility

The standalone PATH executable 0.131.0 reported ChatGPT login but rejected both its default model and the account-configured model with HTTP 400. The Desktop-bundled CLI 0.180.0-alpha.5.1 with the configured gpt-6.3-astra model returned the exact marker BR001_CLI_OK via stdin and --output-last-message in ephemeral read-only mode. A second isolated formatting probe through lab.py run recorded READY and stopped at plan. No participant data or research instructions were sent for these probes. No API key, paid provider fallback or additional billing was requested. Actual account charges were not independently measured.

Run `python3 -m unittest discover -v` here for all offline checks. The compatibility probe is separate from the real manual research thread. Neither a successful probe nor a local test establishes end-to-end CLI scientific capability.

## Clean checkout

A local `git clone --no-local` of 97b3c45 on 2026-12-25 UTC passed all 14 offline tests. The source checker fetched the article, four pinned scripts and the Dryad listing in a fresh cache. Its full check exited with status 1 for the missing original behavioral archive, as expected. The clone remained clean. This verifies the controller and source checks only. There is no behavioral rerun to compare yet.

## Five workstreams · 2026-12-27 UTC

The [session record](../research/adaptive-learning/sessions/2026-12-27.md) distinguishes agent contexts and review roles. A full local clone of [75462cc](https://github.com/dstekanov/research-lab/commit/75462cc95dd923f07805cf51026fa32c91dd5dea) was made with `git clone --no-local`. The clone received the original behavioral ZIP as its only research input. It reused the pinned interpreter and installed browser, fetched fresh public article XML, four pinned MATLAB sources and the Dryad file listing, and remained clean. The [verification record](verification-2026-12-27.json) refers to this checkout, before final navigation and release notes.

| Scope | Local passed | Live passed | What was checked |
|---|---:|---:|---|
| Controller | 14 | — | Existing role, gate, integrity and recovery checks |
| RP-15 | 23 | 3 | Transport, source matching, metadata, denial, local archive and both catalog paths |
| RP-16 | 25 | 2 | Version families, counterexamples, challenges, uncertainty and live Crossref lookup |
| RP-17 | 17 | — | Graph, evidence, states, privacy guards and public timeline |
| BR-001 | 10 | — | Parent regressions, full paired implementation check separately |
| BR-002 | 13 | — | Sampling, endpoints, diagnostics and report package with archive present |
| BR-003A | 5 | — | Coverage, duplicate detection, CSV, links and generated explorer |
| **Unique tests** | **107** | **5** | **112 passed across the runs** |

Default discovery in the pipeline found 82 tests. It passed 79 and skipped three live RP-15 cases by design. The separate live command adds those three and two Crossref cases. On the clean checkout the first live invocation had a DataCite timeout in the adapter test. Both Zenodo cases and both Crossref cases passed. An unchanged rerun of all five passed. No listed skip remains untested. [RP-15](discovery/README.md) tested seven live providers and a local official-author JSON-LD fixture. Historical Dryad file denial was simulated in a hybrid check while the Zenodo catalog was live. No authenticated download was attempted. Availability can change.

### Additional checks

- BR-001's two implementations met their mutual tolerances. The publication comparison still misses its t criterion. BR-002's two fresh fits each reproduced the respective saved JSON values exactly. The [independent comparison](../research/adaptive-learning/experiments/br-002/AUDIT.md) covers sample and control identities. No independent sample or original MATLAB execution.
- The [source audit](../research/adaptive-learning/experiments/br-003a/AUDIT.md) checked primary response digests, normalized titles, evidence fields and twenty priority PDFs outside the clean clone. Raw literature responses stay private. The clone checked internal citations, IDs, exports, supporting hashes and counts. It did not independently reread every paper or test third-party code. The [novelty review](novelty/README.md) replayed all three decisions and the independent challenge. A blocked priority claim intentionally returns status 1.
- Offline Chrome 160.0.8195.45 with Playwright 1.49.1 exercised tree controls, keyboard navigation, filters and proposal states at 1440 × 1000, 390 × 844, 1024 × 768 and 320 × 700. Reviewed [desktop](../docs/screenshots/tree-desktop.png) and [mobile](../docs/screenshots/tree-mobile.png) captures. In a separate local browser check the two new study reports and overview had no uncaught page error, external resource request or horizontal overflow at 1440, 390 and 320 pixels. Other browser engines and screen readers remain untested.
- Study reports regenerated without tracked changes and the tree, navigation and overview matched their builders. [Release validation](release.py) checked 75 digests, parsed JSON and SVG, inspected local Markdown and HTML references and screened all historical paths and blobs in the clone. The check covers repository references and supported HTML anchors. It cannot establish third-party URL stability or guarantee privacy. Additional manual review covered the outgoing commit list, patches, pattern matches and images.

### Replay the release

Run from a full clone using CPython 3.11.9 with [the study pins](../research/adaptive-learning/experiments/br-002/requirements.txt) installed. Supply a verified copy of the original ZIP under the ignored setup-local directory following [BR-002 instructions](../research/adaptive-learning/experiments/br-002/REPRODUCE.md). Set WEB_PYTHON to the executable with Playwright and installed Chrome as in [tree verification](tree/README.md). Live checks contact public metadata endpoints. Use the commands in [RP-16](novelty/README.md) separately for human-readable comparison reports.

```sh
set -e
python3 -m unittest discover -s research-pipeline -v
(cd research-pipeline && RP15_LIVE=1 NOVELTY_LIVE=1 python3 -B -m unittest -v test_discovery.Live novelty.live_test)
python3 research/adaptive-learning/experiments/br-001/sources.py
for study in br-001 br-002 br-003a; do
  (
    cd research/adaptive-learning/experiments/"$study"
    shasum -a 256 -c SHA256SUMS
    python3 -m unittest discover -v
    python3 verify.py
    python3 render.py
  )
done
python3 research-pipeline/tree/build.py --check
python3 research-pipeline/overview.py --check
"$WEB_PYTHON" research-pipeline/tree/browser.py
python3 research-pipeline/release.py
git diff --exit-code
test -z "$(git status --porcelain)"
```

For release, compare the fetched main tip with the inspected parent and require fast-forward ancestry. After an authorized ordinary push, compare `git ls-remote origin refs/heads/main` with `git rev-parse HEAD` and verify the files in a fresh remote clone. Hosting settings are outside this procedure.
