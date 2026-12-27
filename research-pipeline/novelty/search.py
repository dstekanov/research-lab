"""Discovery only. Identity links are distinct from lexical search matches."""

import re
import unicodedata
from urllib.parse import unquote, urlsplit

from .schema import check, identifier, text


def queries(packet):
    from . import validate
    validate(packet)
    study = packet.get("study", {})
    terms = study.get("terms", [])
    method = study.get("method", packet["proposal"])
    base = [packet["question"], method, study.get("dataset", "") + " " + method,
            study.get("hypothesis", packet["question"]) + " null replication",
            study.get("evaluation", packet["proposal"]) + " baseline"]
    return list(dict.fromkeys(q.strip()[:300] for q in
                              terms + base + list(packet["facets"].values())))


def words(value):
    return set(re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", value).casefold()))


def identities(row):
    url = urlsplit(row["url"])
    host = url.netloc.lower()
    path = unquote(url.path).rstrip("/")
    keys = {("url", host, path)}
    if host in ("doi.org", "dx.doi.org"):
        keys.add(("doi", path[1:].casefold()))
    if host in ("arxiv.org", "www.arxiv.org", "export.arxiv.org"):
        match = re.fullmatch(r"/(?:abs|pdf)/((?:[a-z.-]+/)?[0-9.]+)(?:v\d+)?(?:\.pdf)?",
                             path, re.I)
        if match:
            keys.add(("arxiv", match[1].casefold()))
    for doi in row.get("dois", []):
        keys.add(("doi", doi.casefold()))
    if "family" in row:
        keys.add(("reviewed", row["family"]))
    return keys


def groups(rows):
    """Transitive closure of confirmed identities, retaining distinct versions."""
    owners, parent = {}, {}

    def root(key):
        while key != parent[key]:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    for row in rows:
        sid = row["id"]
        parent[sid] = sid
        for key in identities(row):
            other = owners.setdefault(key, sid)
            parent[root(other)] = root(sid)
    result = {}
    for sid in parent:
        result.setdefault(root(sid), []).append(sid)
    return sorted(sorted(ids) for ids in result.values())


def metadata(row):
    from .schema import citation
    identifier(row["id"])
    text(row["title"], "title")
    citation(row["url"])
    if "family" in row:
        identifier(row["family"])
    dois = row.get("dois", [])
    check(isinstance(dois, list) and len(dois) <= 50, "DOIs")
    for doi in dois:
        text(doi, "DOI")
        check(re.fullmatch(r"10\.\d{4,9}/[^\s?#]+", doi), "DOI")


def retrieve(query_list, catalog):
    """Return whole candidate families for any matching indexed record."""
    check(isinstance(query_list, list) and 0 < len(query_list) <= 100, "queries")
    check(isinstance(catalog, list) and len(catalog) <= 5000, "catalog")
    terms = []
    for query in query_list:
        text(query, "query")
        check(words(query), "empty search")
        terms.append(words(query))
    records, hits = {}, {}
    for row in catalog:
        check(isinstance(row, dict) and {"id", "title", "url"} <= row.keys()
              <= {"id", "title", "url", "keywords", "family", "dois", "year"}, "catalog row")
        metadata(row)
        if "year" in row:
            check(type(row["year"]) is int and 1000 <= row["year"] <= 9999, "year")
        if "keywords" in row:
            text(row["keywords"], "keywords")
        sid = row["id"]
        check(sid not in records, "duplicate catalog ID")
        records[sid] = row
        tokens = words(row["title"] + " " + row.get("keywords", ""))
        hits[sid] = [q for q, keys in zip(query_list, terms) if keys <= tokens]
    return [{"versions": [records[i] for i in ids],
             "matched_queries": {i: hits[i] for i in ids if hits[i]}}
            for ids in groups(catalog) if any(hits[i] for i in ids)]
