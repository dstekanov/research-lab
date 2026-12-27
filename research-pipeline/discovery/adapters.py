"""Anonymous catalog queries and bounded projections of public metadata."""
import re
from urllib.parse import urlencode

from . import DRYAD, ZENODO, positive, transport

KINDS = ("doi", "title", "publication", "filename", "author", "lab",
         "checksum", "repository", "related")
PROVIDERS = ("dryad", "zenodo", "datacite", "crossref", "figshare", "osf", "github", "official")
DOI = r"10\.[0-9]{4,9}/[-a-zA-Z0-9._;()/+:]+"
HASH = r"(?:sha256:[a-f0-9]{64}|md5:[a-f0-9]{32})"
FIG = "https://api.figshare.com/v2/articles"


def field(value, limit=300):
    if value is None:
        return None
    if type(value) is int:
        value = str(value)
    if not isinstance(value, str) or not value.strip() or len(value) > limit or not value.isprintable():
        raise ValueError("invalid metadata")
    return value


def doi(value):
    if value is None:
        return None
    value = re.sub(r"^(?:doi:|https://(?:dx\.)?doi\.org/)", "", field(value).lower())
    if not re.fullmatch(DOI, value):
        raise ValueError("invalid DOI")
    return value


def queries(kind, term):
    phrase = '"' + term.replace('\\', '\\\\').replace('"', '\\"') + '"'
    z = "doi:" + phrase if kind == "doi" else phrase
    yield "dryad", "dryad_search", DRYAD + "/search?" + urlencode(dict(q=term, per_page=5))
    yield "zenodo", "zenodo_search", ZENODO + "?" + urlencode(dict(q=z, size=5))
    yield "datacite", "datacite", "https://api.datacite.org/dois?" + urlencode(
        {"query": phrase, "page[size]": 5})
    key = {"author": "query.author", "publication": "query.title"}.get(kind, "query")
    yield "crossref", "crossref", "https://api.crossref.org/works?" + urlencode({key: term, "rows": 5})
    if re.fullmatch(DOI, term):
        for name in ("doi", "resource_doi"):
            yield "figshare", "figshare", FIG + "?" + urlencode({name: term, "page_size": 5})
    if kind in ("title", "publication", "repository"):
        yield "osf", "osf", "https://api.osf.io/v2/nodes/?" + urlencode(
            {"filter[title]": term, "page[size]": 5})
    yield "github", "github", "https://api.github.com/search/repositories?" + urlencode(
        dict(q=phrase + " in:name,description,readme", per_page=5))


def page(provider, doc, event):
    total = None
    if provider == "dryad":
        rows, total = doc["_embedded"]["stash:datasets"], doc["total"]
    elif provider == "zenodo":
        rows, total = doc["hits"]["hits"], doc["hits"]["total"]
        if isinstance(total, dict):
            total = total["value"]
    elif provider == "crossref":
        rows = doc["message"]["items"]
        total = doc["message"].get("total-results")
    elif provider == "github":
        rows, total = doc["items"], doc.get("total_count")
    elif provider == "figshare":
        rows = doc
    else:
        rows, total = doc["data"], doc.get("meta", {}).get("total")
    if not isinstance(rows, list) or len(rows) > 5:
        raise transport.Failure("invalid_page")
    if total is not None and (type(total) is not int or total < len(rows)):
        raise ValueError
    event.update(count=len(rows), total=total,
                 truncated=total > len(rows) if total is not None else len(rows) == 5)
    return rows


def files(provider, items):
    if not isinstance(items, list) or len(items) > 100:
        raise ValueError
    result = []
    for item in items:
        if provider == "dryad":
            name, size = item["path"], item.get("size")
            digest = f'{item.get("digestType")}:{item["digest"]}' if item.get("digest") else None
        elif provider == "zenodo":
            name, size, digest = item["key"], item.get("size"), item.get("checksum")
        elif provider == "figshare":
            name, size = item["name"], item.get("size")
            digest = "md5:" + item["computed_md5"] if item.get("computed_md5") else None
        else:
            name, size = item["name"], item.get("contentSize")
            digest = "sha256:" + item["sha256"] if item.get("sha256") else None
        if not isinstance(name, str) or not field(name) or "/" in name or "\\" in name or name in (".", ".."):
            raise ValueError
        if size is not None and (type(size) is not int or not 0 <= size < 2**63):
            raise ValueError
        digest = field(digest)
        if digest:
            digest = digest.lower()
            if not re.fullmatch(HASH, digest):
                digest = "unsupported_or_invalid"
        result.append(dict(filename=name, size=size, checksum=digest))
    return result


def first(items, key):
    return items[0].get(key) if items else None


def project(provider, doc):
    """Keep stable locators and comparison fields. Never traverse external links."""
    version = revision = license_id = identifier = title = None
    access, related, entries = "unknown", [], []
    if provider == "zenodo":
        record = positive(doc["id"])
        meta = doc["metadata"]
        revision = positive(doc["revision"]) if "revision" in doc else None
        identifier = doi(meta.get("doi") or doc.get("doi"))
        if "doi" in doc and doi(doc["doi"]) != identifier:
            raise ValueError
        title, version = meta.get("title"), meta.get("version")
        license_id = (meta.get("license") or {}).get("id")
        if meta.get("access_right") in ("closed", "restricted", "embargoed"):
            access = "restricted"
        elif doc.get("status") == "published" and meta.get("access_right") == "open":
            access = "open"
        related = [r["identifier"] for r in meta.get("related_identifiers", [])]
        entries = doc.get("files", [])
    elif provider == "dryad":
        record = identifier = doi(doc["identifier"])
        title, version, license_id = doc.get("title"), doc.get("versionNumber"), doc.get("license")
        related = [r["identifier"] for r in doc.get("relatedWorks", [])]
    elif provider == "datacite":
        meta = doc["attributes"]
        record = identifier = doi(doc["id"])
        if "doi" in meta and doi(meta["doi"]) != identifier:
            raise ValueError
        title, version = first(meta.get("titles"), "title"), meta.get("version")
        rights = meta.get("rightsList") or [{}]
        license_id = rights[0].get("rightsIdentifier") or rights[0].get("rights")
        related = [r["relatedIdentifier"] for r in meta.get("relatedIdentifiers", [])]
    elif provider == "crossref":
        record = identifier = doi(doc["DOI"])
        title = (doc.get("title") or [None])[0]
        license_id = first(doc.get("license"), "URL")
        related = [r["id"] for group in doc.get("relation", {}).values() for r in group]
    elif provider == "github":
        record = title = field(doc["full_name"])
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", record, re.ASCII):
            raise ValueError
        license_id = (doc.get("license") or {}).get("spdx_id")
        if doc.get("private") is False:
            access = "public_metadata"
    elif provider == "osf":
        record, meta = doc["id"], doc["attributes"]
        if not re.fullmatch("[a-z0-9]{3,20}", record):
            raise ValueError
        title, identifier = meta["title"], doi(meta.get("doi"))
        if meta.get("public") is True:
            access = "public_metadata"
        link = doc.get("relationships", {}).get("license", {}).get("data")
        license_id = link and link.get("id")
    elif provider == "figshare":
        record, identifier = positive(doc["id"]), doi(doc.get("doi"))
        title, version = doc.get("title"), doc.get("version")
        license_id = (doc.get("license") or {}).get("name")
        if doc.get("is_embargoed") or doc.get("is_confidential"):
            access = "restricted"
        elif doc.get("is_public") is True:
            access = "public_metadata"
        entries = doc.get("files", [])
        if doc.get("resource_doi"):
            related.append(doc["resource_doi"])
    else:
        if doc["@type"] != "Dataset":
            raise ValueError
        record = field(doc["url"])
        if not re.fullmatch(r"https://[a-zA-Z0-9.-]+/[\w./~-]*", record):
            raise ValueError
        title, identifier = doc["name"], doi(doc.get("identifier"))
        version, license_id = doc.get("version"), doc.get("license")
        entries = doc.get("distribution", [])
        if isinstance(entries, dict):
            entries = [entries]
        related = doc.get("sameAs", [])
        if isinstance(related, str):
            related = [related]
    if not field(record) or not isinstance(related, list):
        raise ValueError
    links = []
    for value in related[:30]:
        try:
            if doi(value):
                links.append(doi(value))
        except ValueError:
            continue
    return dict(provider=provider, record=field(record), doi=identifier, title=field(title, 600),
                version=field(version), revision=revision, license=field(license_id), access=access,
                related=links, files=files(provider, entries))
