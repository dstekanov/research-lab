# Scout dataset discovery

Run from `research-pipeline/` with Python 3.11 and the standard library.
The [frozen BR-001 check](PLAN.md) and reusable Scout searches share a
bounded metadata transport. Neither selects a dataset, downloads files,
opens archive members, changes controller state or grants reuse permission.

## Offline checks

```sh
python3 -B -m unittest -v test_discovery.Discovery test_discovery.Transport test_discovery.Scout test_discovery.Snapshots
python3 -B -m discovery search --markdown
python3 -B -m discovery known
```

Unit tests use synthetic inputs. The last two commands use private probes
under the repository's `.local/` and digest the existing
`setup-local/cannonBehavData_forDryad.zip`. Missing probes or archive are
reported. Replay UTC is the time of verification. The request URL describes
the expected query and the response hash identifies the saved bytes.

* `search` checks Dryad dataset version 2, listing 43267, file version 32440
  and file 154749 using `dryad.json` and `files.json`. Regardless of failure it
  searches Zenodo for `doi:"10.5061/dryad.570pf8n"` using `search0.json`.
  The known answer informed development. No mirror ID enters this search.
* `known` checks only Zenodo 5034463 using `zenodo.json`. Preserve the search
  result separately even when this fallback succeeds.
* Both compare DOI, exact unique filename, 1,337,958 bytes, repository
  checksum, local SHA-256 and MD5 against the [reviewed pins](../../research/adaptive-learning/experiments/br-001/ARTIFACTS.md).
  The saved Zenodo hit and explicit record report CC0, open access and
  matching MD5. The strong SHA-256 verifies the local archive. MD5 provides
  weak corroboration of the mirror. Dryad login is historical download
  evidence. Public listing access and present download access are separate.
  Zenodo revision is independent of dataset version.

## General searches

`scout` accepts one or more independent search terms for one dataset.
Each term generates applicable searches. Use only reviewed public metadata.
Offline is the default and reads URL-keyed private cache entries. This
example works without a cache using a synthetic official catalog.

```sh
echo '[{"@type":"Dataset","name":"Example","url":"https://example.org/lab/data","version":"2","license":"CC0-1.0","distribution":[{"name":"example.csv","contentSize":42}]}]' | python3 -B -m discovery scout --provider official --official-stdin --filename example.csv --size 42 --version official=2 --markdown
python3 -B -m discovery scout --doi 10.5061/dryad.570pf8n --provider zenodo --provider dryad
python3 -B -m discovery scout --publication "Statistical context" --related 10.7554/eLife.46975
python3 -B -m discovery scout --author "Example Group" --lab "Example Lab" --repository "example/project" --title "Example"
python3 -B -m discovery scout --checksum sha256:62ab36d9dc0c223be0d7cfaf852c0559f77b172f9f8d7636cc022745f53187e6
```

| Provider | Coverage |
| --- | --- |
| dryad | Metadata search and version-specific file listing |
| zenodo | DOI field or quoted catalog query and inline files |
| datacite, crossref | Registry searches, license and related DOI evidence, including publications |
| figshare | DOI and resource DOI filters followed by numeric article detail |
| osf | Node title filter for title, publication and repository terms |
| github | Repository name, description and README search. Code licenses may exclude data |
| official | Reviewed author or lab Dataset JSON-LD supplied via stdin, no arbitrary URL requests |

The official adapter accepts an array of up to 25 Dataset objects as above.
Provide a public HTTPS landing URL, optional DOI identifier, creator,
publisher, citation, sameAs DOI list, and distribution objects with name,
integer contentSize and optional hex sha256. Confirm authorship independently.
Search matches any supplied field. Filename matching is case sensitive.
Other catalogs may omit filenames or digests from their index. Combine
terms with a title or DOI to compare returned file metadata. Follow up
related identifiers explicitly with `--related`. No automatic link traversal.

## Scout handoff

Before preparing Scout, collect evidence for the required sources. Example
using the Python API with comparison pins kept out of the query follows.

```python
from discovery import BR001
from discovery.scout import investigate, scout_section

manifest = investigate({"doi": BR001.doi}, providers=["dryad", "zenodo"],
                       filename=BR001.filename, size=BR001.size,
                       checksum="md5:" + BR001.md5, versions={"dryad": "2"})
print(scout_section(manifest))
```

Default stdout is private JSON with seeds or pins, response hashes, UTC,
attempts, access, license, candidate IDs and file evidence. Candidate
attempt indexes are zero-based. Deduplication uses provider and record ID,
preserving mirrors and flagging conflicts. Use `--markdown` for a compact
`## Sources and search limits` section. Review identifiers, queries, dates,
license scope, gaps and source terms before merging that section once into
Scout's report. Keep raw responses and saved reports private in `.local/`.
Do not copy raw output into controller inputs. Required missing evidence
remains BLOCKED. This adapter leaves preparation and submission to the owner.

* General `verified_file` requires a unique catalog SHA-256 match to a known
  pin and any supplied filename and size. This compares metadata only.
  `probable_match` includes DOI-only, filename-only and weak MD5 evidence.
* `version_mismatch` compares provider-specific labels literally.
  `inaccessible` records restrictions or denial. Failed requests without
  a record remain in attempts. `unresolved` includes conflicts and ambiguous
  files. Review the independent access, version and file fields in all cases.
* Exit 0 means at least one Scout candidate or, for BR-001, Zenodo pin
  agreement. Exit 1 means neither applicable condition was met. Exit 2
  indicates usage or input errors. No exit code authorizes substitution.

## Opt-in public metadata verification

Only run where anonymous queries are permitted. Check applicable terms first.

```sh
python3 -B -m discovery search --live
python3 -B -m discovery known --live
python3 -B -m discovery scout --doi 10.5061/dryad.570pf8n --live --cache --timeout 12 --retries 1
python3 -B -m discovery scout --doi 10.5061/dryad.570pf8n --markdown
RP15_LIVE=1 python3 -B -m unittest -v test_discovery.Live
```

`--live --cache` refreshes raw snapshots by URL under `.local/`. Without
`--live`, `--cache` also switches BR-001 from named probes to snapshots.
Check saved timestamps for staleness. Live tests check the known answer
after search and separately by ID, and smoke-test public adapter responses.

Only anonymous HTTPS JSON GETs to fixed routes are allowed. No credentials,
cookies, redirects or file downloads. Limits are five hits per query, 100
files per record and 4,000,000 bytes per response. Incomplete Dryad listings
fail closed. Socket timeout and elapsed body-read checks use 1–60 seconds
(default 12). DNS and total run time have no hard deadline. Choose 0–3
retries (default 0) for transient failures with exponential delays.
Scout pauses a provider after denial or rate limiting. Empty, truncated,
unavailable or changed APIs cannot establish dataset absence.

## BR-001 · 2026-12-27 UTC

[Reviewed discovery manifest](BR-001.json) records the DOI search and explicit check separately. Both matched the existing behavioral file to the public Zenodo catalog. Use the live commands above with `--cache --retries 1` to refresh each lookup. API response bytes and timestamps can change. A plain quoted DOI had missed the record during development. The field-specific search found it. Anonymous access to Dryad metadata succeeded. We did not retest the historical download denial.

The coordinator also simulated a denied origin with a live Zenodo search. This hybrid check used a stub for Dryad alone. All network adapters separately returned valid metadata responses. The OSF title probe returned no hits. The official author adapter consumed a local synthetic catalog. None of these probes selected a substitute file. The manifest includes a bounded projection of the wider catalog attempts and omits unrelated candidate metadata.

```sh
python3 -B -m discovery scout --live --cache --timeout 8 --doi 10.5061/dryad.570pf8n
python3 -B -m discovery scout --live --cache --provider osf --title 'Statistical context dictates the relationship between feedback-related EEG signals and learning'
python3 -B - <<'PY'
from discovery import discover, transport
def reader(url, event):
    if event["step"] == "dryad":
        raise transport.Failure("access_denied")
    return transport.Reader(online=True)(url, event)
r = discover(reader=reader)
assert r["attempts"][0]["status"] == "access_denied"
assert any(c.get("record") == 5034463 and c["pins_agree"] for c in r["candidates"])
PY
```
