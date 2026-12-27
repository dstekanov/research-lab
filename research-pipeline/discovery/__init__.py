"""Scout metadata evidence for manual review."""

import hashlib
import re
from dataclasses import dataclass
from urllib.parse import quote, urlencode

from . import transport


@dataclass(frozen=True)
class Pin:
    doi: str
    filename: str
    size: int
    sha256: str
    md5: str
    dryad_version: int
    listing: int
    file_version: int
    file_id: int

    def __post_init__(self):
        for value, pattern in (
            (self.doi, r"10\.5061/dryad\.[a-z0-9.]+"),
            (self.filename, r"[A-Za-z0-9][A-Za-z0-9_.-]{0,199}"),
            (self.sha256, "[a-f0-9]{64}"),
            (self.md5, "[a-f0-9]{32}"),
        ):
            if not isinstance(value, str) or not re.fullmatch(pattern, value):
                raise ValueError("invalid pin")
        for value in (self.size, self.dryad_version, self.listing, self.file_version, self.file_id):
            positive(value)


def positive(value):
    if type(value) is not int or not 0 < value < 2**63:
        raise ValueError("invalid integer")
    return value


BR001 = Pin("10.5061/dryad.570pf8n", "cannonBehavData_forDryad.zip", 1337958,
            "62ab36d9dc0c223be0d7cfaf852c0559f77b172f9f8d7636cc022745f53187e6",
            "235fad11706c1b93c7a12b55fcde5757", 2, 43267, 32440, 154749)
DRYAD = "https://datadryad.org/api/v2"
ZENODO = "https://zenodo.org/api/records"


def local_check(pin):
    folder = transport.ROOT / "setup-local"
    path = folder / pin.filename
    try:
        if folder.is_symlink() or path.is_symlink() or not path.is_file():
            return "unavailable"
        if path.stat().st_size != pin.size:
            return "size_mismatch"
        sha = hashlib.sha256()
        md5 = hashlib.md5(usedforsecurity=False)
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(65536), b""):
                sha.update(chunk)
                md5.update(chunk)
        if sha.hexdigest() != pin.sha256:
            return "sha256_mismatch"
        return "match" if md5.hexdigest() == pin.md5 else "md5_mismatch"
    except (OSError, ValueError):
        return "unavailable"


def file_check(files, pin, *, dryad=False):
    key = "path" if dryad else "key"
    if not isinstance(files, list) or any(not isinstance(f[key], str) for f in files):
        raise ValueError
    matches = [f for f in files if f[key] == pin.filename]
    if len(matches) != 1:
        return "duplicate_filename" if matches else "filename_missing"
    item = matches[0]
    if positive(item["size"]) != pin.size:
        return "size_mismatch"
    if dryad:
        links = item["_links"]
        if links["stash:version"]["href"] != f"/api/v2/versions/{pin.file_version}":
            return "file_version_mismatch"
        if links["self"]["href"] != f"/api/v2/files/{pin.file_id}":
            return "file_id_mismatch"
        dataset = quote("doi:" + pin.doi, safe="")
        if links["stash:dataset"]["href"] != f"/api/v2/datasets/{dataset}":
            return "file_dataset_mismatch"
        algorithm, digest = item.get("digestType"), item.get("digest")
    else:
        checksum = item.get("checksum")
        if not checksum:
            return "digest_missing"
        algorithm, digest = checksum.split(":", 1)
    if not algorithm or not digest:
        return "digest_missing"
    algorithm = algorithm.lower()
    expected = {"md5": pin.md5, "sha256": pin.sha256}.get(algorithm)
    if expected is None:
        return "unsupported_digest"
    if not re.fullmatch("[a-fA-F0-9]{%d}" % len(expected), digest):
        return "invalid_digest"
    return algorithm + "_match" if digest.lower() == expected else "digest_mismatch"


def dryad_candidates(pin, get):
    identifier = "doi:" + pin.doi

    def dataset(doc):
        version = positive(doc["versionNumber"])
        listing = doc["_links"]["stash:version"]["href"]
        if doc["identifier"] != identifier:
            raise transport.Failure("doi_mismatch")
        if version != pin.dryad_version or listing != f"/api/v2/versions/{pin.listing}":
            raise transport.Failure("version_mismatch")
        return doc.get("license") == "https://spdx.org/licenses/CC0-1.0.html"

    cc0 = get("dryad", DRYAD + "/datasets/" + quote(identifier, safe=""), dataset)
    if cc0 is None:
        return []

    def listing(doc):
        files = doc["_embedded"]["stash:files"]
        if doc["_links"]["self"]["href"] != endpoint:
            raise transport.Failure("listing_mismatch")
        if any(type(doc[k]) is not int or doc[k] != len(files) for k in ("total", "count")):
            raise transport.Failure("incomplete_listing")
        return [dict(provider="dryad", version=pin.dryad_version, listing=pin.listing,
                     doi_match=True, cc0=cc0, file=file_check(files, pin, dryad=True))]

    endpoint = f"/api/v2/versions/{pin.listing}/files?per_page=100"
    return get("files", "https://datadryad.org" + endpoint, listing) or []


def zenodo(doc, pin, known):
    record = positive(doc["id"])
    meta = doc["metadata"]
    version = meta.get("version")
    if version is not None and (
        len(version) > 40 or not re.fullmatch(r"[vV]?\d+(?:\.\d+){0,3}", version, re.ASCII)
    ):
        version = "unrecognized"
    return dict(provider="zenodo", record=record, version=version,
                revision=positive(doc["revision"]),
                record_match=known is None or record == known,
                doi_match=doc["doi"] == meta["doi"] == pin.doi,
                cc0=meta.get("license", {}).get("id") == "cc-zero",
                public=doc.get("status") == "published" and meta.get("access_right") == "open",
                file=file_check(doc["files"], pin))


def discover(pin=BR001, *, known=None, reader=transport.replay):
    """Search by DOI or check only a specified Zenodo record."""
    if known is not None:
        positive(known)
    events = []
    candidates = []
    local = local_check(pin)

    def get(step, url, parse):
        return transport.attempt(reader, events, step, url, parse)

    if known is None:
        candidates.extend(dryad_candidates(pin, get))

        def search(doc):
            hits = doc["hits"]["hits"]
            total = doc["hits"]["total"]
            if not isinstance(hits, list) or type(total) is not int or total < len(hits):
                raise ValueError
            if len(hits) > 5:
                raise transport.Failure("oversized_page")
            events[-1].update(total=total, truncated=total > len(hits))
            return hits

        query = urlencode({"q": f'doi:"{pin.doi}"', "size": 5})
        records = get("search0", ZENODO + "?" + query, search) or []
    else:
        records = get("zenodo", f"{ZENODO}/{known}", lambda doc: [doc]) or []

    seen = {}
    for index, doc in enumerate(records):
        try:
            row = zenodo(doc, pin, known)
        except (KeyError, TypeError, ValueError, AttributeError):
            events[-1].setdefault("malformed_records", []).append(index)
            continue
        previous = seen.get(row["record"])
        if previous:
            if previous != row:
                previous["conflict"] = True
            events[-1].setdefault("duplicate_records", []).append(row["record"])
        else:
            seen[row["record"]] = row
            candidates.append(row)

    for row in candidates:
        origin = row["provider"] == "dryad"
        row["attempts"] = [0, 1] if origin else [len(events) - 1]
        row["license"] = "CC0-1.0" if row["cc0"] else None
        row["access"] = ("historical_login" if origin and pin == BR001 else
                         "open" if row.get("public") else "unknown")
        row["pins_agree"] = (
            local == "match" and row["doi_match"] and row.get("record_match", True)
            and not row.get("conflict") and row["file"] in ("md5_match", "sha256_match")
        )
        if row["pins_agree"]:
            row["status"] = "verified_file"
        elif row["file"] == "file_version_mismatch":
            row["status"] = "version_mismatch"
        elif (row["doi_match"] and row.get("record_match", True) and not row.get("conflict")
              and local in ("match", "unavailable")
              and row["file"] in ("digest_missing", "unsupported_digest", "md5_match", "sha256_match")):
            row["status"] = "probable_match"
        else:
            row["status"] = "unresolved"
    return dict(schema=1, mode="search" if known is None else "known", doi=pin.doi,
                filename=pin.filename, expected_bytes=pin.size, expected_sha256=pin.sha256,
                expected_md5=pin.md5,
                local=local, attempts=events, candidates=candidates)
