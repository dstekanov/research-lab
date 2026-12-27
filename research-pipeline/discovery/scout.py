"""Multi-catalog Scout evidence. No automatic selection or acquisition."""
import json
import re
from urllib.parse import unquote

from . import DRYAD, positive, transport
from .adapters import FIG, HASH, KINDS, PROVIDERS, doi, field, files, page, project, queries

INVALID = (ValueError, KeyError, IndexError, TypeError, AttributeError, OverflowError)
DENIED = {"access_denied", "login", "html_or_login"}


def official_hit(row, doc, seeds):
    """Search only indexed fields in the supplied public Dataset descriptions."""
    def names(value):
        values = value if isinstance(value, list) else [value]
        return [v.get("name") if isinstance(v, dict) else v for v in values]

    index = dict(doi=[row["doi"]], title=[row["title"]], repository=[row["record"]],
                 author=names(doc.get("creator")), lab=names(doc.get("publisher")),
                 publication=names(doc.get("citation")), related=row["related"],
                 filename=[f["filename"] for f in row["files"]],
                 checksum=[f["checksum"] for f in row["files"]])
    for key, term in seeds.items():
        if key in ("filename", "checksum", "doi"):
            if term in index[key]:
                return True
        elif any(term.casefold() in v.casefold() for v in index[key] if isinstance(v, str)):
            return True
    return False


def compare(row, expected):
    """Check a single unambiguous file against caller-supplied evidence."""
    name, digest = expected["filename"], expected["checksum"]
    candidates = [f for f in row["files"] if
                  (f["filename"] == name if name else digest and f["checksum"] == digest)]
    row["file"] = "no_evidence"
    if len(candidates) > 1:
        row["file"] = "ambiguous"
    elif candidates:
        item = candidates[0]
        row["file"] = "metadata_only"
        if expected["size"] is not None and item["size"] not in (None, expected["size"]):
            row["file"] = "size_mismatch"
        elif digest and item["checksum"] == digest:
            row["file"] = digest.split(":")[0] + "_match"
        elif digest and (item["checksum"] or "").startswith(digest.split(":")[0] + ":"):
            row["file"] = "digest_mismatch"
    elif name and row["files"]:
        row["file"] = "filename_missing"

    required = expected["versions"].get(row["provider"])
    row["version_check"] = ("unknown" if not required or not row["version"] else
                            "match" if required == row["version"] else "mismatch")
    target = expected["doi"]
    row["doi_match"] = row["doi"] == target if target and row["doi"] else None
    if row.get("conflict") or row["doi_match"] is False:
        return "unresolved"
    if row["version_check"] == "mismatch":
        return "version_mismatch"
    if row["access"] in ("restricted", "inaccessible"):
        return "inaccessible"
    if row["file"] in ("size_mismatch", "digest_mismatch", "ambiguous", "filename_missing"):
        return "unresolved"
    if row["file"] == "sha256_match" and (
            expected["size"] is None or candidates[0]["size"] is not None):
        return "verified_file"
    if row["doi_match"] or candidates or (target and target in row["related"]):
        return "probable_match"
    return "unresolved"


def enrich(provider, doc, row, get):
    if provider == "dryad":
        link = doc["_links"]["stash:version"]["href"]
        if not re.fullmatch(r"/api/v2/versions/[1-9][0-9]{0,17}", link):
            raise ValueError
        endpoint = link + "/files?per_page=100"

        def listing(data):
            items = data["_embedded"]["stash:files"]
            if data["_links"]["self"]["href"] != endpoint or any(
                    type(data[k]) is not int or data[k] != len(items) for k in ("total", "count")):
                raise transport.Failure("incomplete_listing")
            for item in items:
                dataset = item.get("_links", {}).get("stash:dataset")
                if dataset and unquote(dataset["href"]).lower() != "/api/v2/datasets/doi:" + row["doi"]:
                    raise transport.Failure("file_dataset_mismatch")
            return files(provider, items)

        row["files"] = get("files", DRYAD + endpoint.removeprefix("/api/v2"), listing) or []
    elif provider == "figshare":
        def detail(data):
            result = project(provider, data)
            if result["record"] != row["record"] or (row["doi"] and result["doi"] != row["doi"]):
                raise transport.Failure("record_mismatch")
            return result

        row.update(get("figshare_detail", FIG + "/" + row["record"], detail) or {})


def investigate(seeds, *, providers=PROVIDERS, reader=None, official=(), filename=None,
                checksum=None, size=None, versions=None, target_doi=None):
    """Combine independent public search terms for one dataset."""
    if not isinstance(seeds, dict) or not 1 <= len(seeds) <= len(KINDS):
        raise ValueError("invalid search")
    seeds = seeds.copy()
    for kind, term in seeds.items():
        if kind not in KINDS or not isinstance(term, str) or not field(term):
            raise ValueError("invalid search")
        if kind == "doi":
            seeds[kind] = doi(term)
    if not isinstance(providers, (tuple, list)) or not providers or any(
            p not in PROVIDERS for p in providers):
        raise ValueError("invalid providers")
    if not isinstance(official, (list, tuple)) or len(official) > 25:
        raise ValueError("invalid catalog")
    if versions is not None and not isinstance(versions, dict):
        raise ValueError("invalid versions")
    versions = {k: field(v, 60) for k, v in (versions or {}).items()}
    if any(k not in PROVIDERS or not v for k, v in versions.items()):
        raise ValueError("invalid version")
    for key, value in (("filename", filename), ("checksum", checksum), ("doi", doi(target_doi))):
        if value is not None and key in seeds and seeds[key] != value:
            raise ValueError("conflicting evidence")
    filename = seeds.get("filename", filename)
    checksum = seeds.get("checksum", checksum)
    if filename is not None:
        files("official", [{"name": filename}])
    if checksum is not None and (not isinstance(checksum, str) or not re.fullmatch(HASH, checksum)):
        raise ValueError("invalid checksum")
    if size is not None:
        positive(size)
    expected = dict(doi=seeds.get("doi", doi(target_doi)), filename=filename,
                    checksum=checksum, size=size, versions=versions)
    events, seen, stopped = [], {}, set()
    reader = reader or transport.Reader(cache=True)

    def search(provider, step, url, kind, read):
        def get(action, endpoint, parse):
            def guarded(url, event):
                if provider in stopped:
                    raise transport.Failure("provider_paused")
                return read(url, event)

            value = transport.attempt(guarded, events, action, endpoint, parse)
            if events[-1]["status"] in DENIED or events[-1].get("http") == 429:
                stopped.add(provider)
            events[-1].update(seed=kind, provider=provider)
            return value

        hits = get(step, url, lambda data: page(provider, data, events[-1]))
        origin = len(events) - 1
        for index, doc in enumerate(hits or []):
            start = len(events)
            try:
                row = project(provider, doc)
                if provider == "official" and not official_hit(row, doc, seeds):
                    continue
            except INVALID:
                events[origin].setdefault("malformed_records", []).append(index)
                continue
            try:
                enrich(provider, doc, row, get)
            except INVALID:
                events[origin].setdefault("invalid_listing_links", []).append(index)
            if len(events) > start and events[-1]["status"] in ("file_dataset_mismatch", "record_mismatch"):
                row["conflict"] = True
            if len(events) > start and events[-1]["status"] in DENIED:
                row["access"] = "inaccessible"
            trace = [origin, *range(start, len(events))]
            key = provider, row["record"]
            if key in seen:
                previous = seen[key]
                if any(previous.get(k) != v for k, v in row.items()):
                    previous["conflict"] = True
                    previous.setdefault("alternatives", []).append(row)
                previous["attempts"].extend(trace)
            else:
                row["attempts"] = trace
                seen[key] = row

    for kind, term in seeds.items():
        for provider, step, url in queries(kind, term):
            if provider in providers:
                search(provider, step, url, kind, reader)
    if "official" in providers:
        for offset in range(0, len(official), 5):
            def catalog(url, event, offset=offset):
                return json.dumps({"data": official[offset:offset + 5]}, allow_nan=False).encode()
            search("official", "official", "reviewed:Dataset", "catalog", catalog)
    for row in seen.values():
        row["status"] = compare(row, expected)
    return dict(schema=1, mode="scout", seeds=seeds, expected=expected,
                attempts=events, candidates=list(seen.values()))


def scout_section(report):
    """A narrow Markdown projection for the Scout report's required heading."""
    lines = ["## Sources and search limits", "",
             f"Dataset discovery ({report['mode']}). Manual review required. "
             "Keep required missing evidence BLOCKED. No downloads attempted.", ""]
    for i, event in enumerate(report["attempts"]):
        state = "inaccessible" if event["status"] in DENIED else event["status"]
        if "http" in event:
            state += f" HTTP {event['http']}"
        gaps = [k for k in ("truncated", "malformed_records", "invalid_listing_links")
                if event.get(k)]
        lines.append(f"- [{i}] {event['utc']} {event['step']} "
                     f"({event.get('seed', report['mode'])}, {event.get('source', report.get('source', 'snapshot'))}) "
                     f"{state} {' '.join(gaps)}".rstrip())
    if not report["attempts"]:
        lines.append("- No applicable catalog queries.")
    if not report["candidates"]:
        lines.append("- No candidates resolved. Coverage is incomplete.")
    if "local" in report:
        lines.append(f"- Local digest check for `{report['filename']}` ({report['expected_bytes']} bytes) "
                     f"{report['local']}. MD5 only corroborates the pinned local SHA-256.")
    for row in report["candidates"]:
        record = row.get("record", row.get("doi", report.get("doi")))
        if row["provider"] == "official":
            record = "reviewed catalog"
        license_id = row.get("license") or "unknown"
        if not re.fullmatch(r"[A-Za-z0-9 ._-]{1,48}", license_id):
            license_id = "see private manifest"
        version = str(row.get("version") or "unknown")
        if not re.fullmatch(r"[a-zA-Z0-9._-]{1,40}", version):
            version = "see private manifest"
        lines.append(f"- {row['provider']} `{record}` {row['status']}, {row['file']}, "
                     f"version {version}, license {license_id}, access {row['access']}, "
                     f"attempts {row['attempts']}")
    lines.append("\nReview the private manifest for exact queries, pins and conflicts. "
                 "Catalog coverage is bounded. Metadata cannot establish download access.")
    return "\n".join(lines)
