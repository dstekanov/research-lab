"""Offline, source-by-source comparison of a proposed contribution."""

import hashlib
import json
from urllib.parse import urlsplit

from .schema import check, day, fields, identifier, loads, text
from .review import enrich, validate_study
from .search import metadata

__all__ = ["assess", "loads", "validate"]


def validate(packet):

    fields(packet, "id question proposal as_of", "facets sources searches gaps challenges", "study")
    identifier(packet["id"])
    cutoff = day(packet["as_of"])
    facets = packet["facets"]
    check(isinstance(facets, dict) and 1 <= len(facets) <= 40, "facets")
    for key, description in facets.items():
        identifier(key)
        text(description, "facet description")
    for key in ("sources", "searches", "gaps", "challenges"):
        check(isinstance(packet[key], list), key)
    for gap in packet["gaps"]:
        text(gap, "gap")

    sources, urls = {}, set()
    check(len(packet["sources"]) <= 500, "source count")
    for source in packet["sources"]:
        fields(source, "id title url access finding", "year comparisons", "family dois")
        sid = source["id"]
        metadata(source)
        url = urlsplit(source["url"])
        canonical = (url.netloc.lower(), url.path.rstrip("/"))
        check(sid not in sources and canonical not in urls, "duplicate source")
        sources[sid] = source
        urls.add(canonical)
        year = source["year"]
        check(type(year) is int and 1000 <= year <= cutoff.year, "year")
        access = source["access"]
        check(access in ("primary", "indirect", "lead", "unavailable"), "access")
        comparisons = source["comparisons"]
        check(isinstance(comparisons, dict) and comparisons.keys() <= facets.keys(),
              "comparisons")
        if access == "primary":
            check(comparisons.keys() == facets.keys(), "primary facet coverage")
        if access in ("lead", "unavailable"):
            check(not comparisons, "unverified comparisons")
        for cell in comparisons.values():
            fields(cell, "relation locator reason")
            check(cell["relation"] in ("same", "different", "unknown"), "relation")

    if "study" in packet:
        validate_study(packet["study"], sources)

    for search in packet["searches"]:
        fields(search, "date index query status limits", "records")
        check(day(search["date"]) <= cutoff, "search date")
        check(search["status"] in ("complete", "limited", "failed"), "search status")
        records = search["records"]
        check(isinstance(records, list) and all(isinstance(i, str) and i in sources
              for i in records) and len(records) == len(set(records)), "search records")
        check(search["status"] != "failed" or not records, "failed search records")

    for issue in packet["challenges"]:
        fields(issue, "source facet objection", "resolution")
        check(issue["source"] in sources and issue["facet"] in facets, "challenge target")
        ruling = issue["resolution"]
        if ruling is not None:
            fields(ruling, "source locator reason relation")
            check(ruling["source"] in sources, "ruling source")
            cited = sources[ruling["source"]]
            check(cited["access"] == "primary", "ruling requires primary evidence")
            target = sources[issue["source"]]
            cell = target["comparisons"].get(issue["facet"])
            check(cell and cell["relation"] == ruling["relation"]
                  and ruling["relation"] != "unknown", "ruling mismatch")


def assess(packet):
    """Return a deterministic decision with the full input and a replayable trace."""
    validate(packet)
    blockers = list(packet["gaps"])
    trace = {}
    matches = []
    if not packet["searches"]:
        blockers.append("Document a completed search and its scope.")
    recorded = set()
    for i, search in enumerate(packet["searches"], 1):
        recorded.update(search["records"])
        if search["status"] != "complete":
            blockers.append(f"Resolve search {i} ({search['status']}).")
    if not packet["sources"]:
        blockers.append("Supply a checked primary comparator.")
    for source in packet["sources"]:
        sid = source["id"]
        if sid not in recorded:
            blockers.append(f"Record how {sid} was located.")
        cells = source["comparisons"]
        groups = {label: [] for label in ("same", "different", "unknown")}
        for key in sorted(packet["facets"]):
            groups[cells.get(key, {}).get("relation", "unknown")].append(key)
        trace[sid] = groups
        if source["access"] != "primary":
            blockers.append(f"{sid} requires primary review ({source['access']}).")
        elif groups["unknown"]:
            blockers.append(f"{sid} requires evidence for " + ", ".join(groups["unknown"]))
        elif not groups["different"]:
            matches.append(sid)
    for issue in packet["challenges"]:
        if issue["resolution"] is None:
            blockers.append(f"Resolve challenge on {issue['source']} / {issue['facet']}.")

    if blockers:
        decision = "BLOCKED"
    elif matches:
        decision = "REPLICATION_ONLY"
    elif any(row["same"] for row in trace.values()):
        decision = "CANDIDATE_DELTA"
    else:
        decision = "INCONCLUSIVE"
        blockers.append("Find a closer primary comparator with a shared facet.")
    encoded = json.dumps(packet, sort_keys=True, separators=(",", ":")).encode()
    return enrich({"rule_version": 2, "input_sha256": hashlib.sha256(encoded).hexdigest(),
            "decision": decision, "blockers": blockers, "full_matches": matches,
            "by_source": trace, "packet": json.loads(encoded)})
