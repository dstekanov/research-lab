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
