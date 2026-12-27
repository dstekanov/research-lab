"""Review annotations and deterministic evidence checks."""

from .schema import check, fields, identifier, text
from .search import groups

AXES = "question method dataset model assumptions evaluation findings contribution".split()
RUBRIC = {
    "Interesting": "Who asks the question and which competing predictions matter?",
    "Novel": "Which operational difference survives the closest published test?",
    "Fruitful": "Which follow-up changes after a null or contrary result?",
    "Useful": "Who would change a decision and how?",
    "Verifiable": "Can a reviewer trace inputs, controls and the falsifier?",
    "Comparative advantage": "What improves over the strongest alternative at comparable cost?",
}


def validate_study(study, sources):
    fields(study, "hypothesis method dataset model assumptions evaluation contribution",
           "terms comparisons claims rubric")
    check(isinstance(study["terms"], list) and len(study["terms"]) <= 40, "terms")
    for term in study["terms"]:
        text(term, "term")
    matrix = study["comparisons"]
    check(isinstance(matrix, dict) and matrix.keys() <= sources.keys(), "matrix")
    for sid, cells in matrix.items():
        check(sources[sid]["access"] in ("primary", "indirect")
              and isinstance(cells, dict) and cells.keys() <= set(AXES), "axes")
        for cell in cells.values():
            fields(cell, "summary locator relation reason")
            check(cell["relation"] in ("same", "different", "unknown"), "axis relation")
    claims = study["claims"]
    check(isinstance(claims, dict), "claims")
    for key, claim in claims.items():
        identifier(key)
        fields(claim, "statement", "evidence")
        check(isinstance(claim["evidence"], list), "evidence")
        for item in claim["evidence"]:
            fields(item, "source locator stance reason")
            check(item["source"] in sources and
                  sources[item["source"]]["access"] == "primary", "claim source")
            check(item["stance"] in ("supports", "contradicts", "null", "unclear"), "stance")
    ratings = study["rubric"]
    check(isinstance(ratings, dict) and ratings.keys() <= RUBRIC.keys(), "rubric")
    for rating in ratings.values():
        fields(rating, "judgment reason", "claims")
        check(rating["judgment"] in ("supported", "challenged", "mixed"), "judgment")
        refs = rating["claims"]
        check(isinstance(refs, list) and refs and all(isinstance(k, str) and k in claims
              and any(e["stance"] != "unclear" for e in claims[k]["evidence"])
              for k in refs), "rubric evidence")


def enrich(report):
    packet = report["packet"]
    study = packet.get("study", {})
    matrix = {}
    for source in packet["sources"]:
        sid = source["id"]
        cells = study.get("comparisons", {}).get(sid, {})
        matrix[sid] = {axis: cells.get(axis, {"relation": "unknown"}) for axis in AXES}
    proposed = {axis: study.get(axis) for axis in AXES}
    proposed.update(question=packet["question"], hypothesis=study.get("hypothesis"),
                    contribution=study.get("contribution", packet["proposal"]))
    families = groups(packet["sources"])
    report.update(families=families, comparison={"proposed": proposed, "sources": matrix})
    gaps = {}
    for facet in packet["facets"]:
        buckets = {key: [] for key in ("same", "different", "unknown")}
        for source in packet["sources"]:
            sid = source["id"]
            relation = source["comparisons"].get(facet, {}).get("relation", "unknown")
            buckets[relation if source["access"] == "primary" else "unknown"].append(sid)
        status = ("precedent" if buckets["same"] else
                  "unknown" if buckets["unknown"] or not buckets["different"] else
                  "difference in reviewed set")
        gaps[facet] = dict(buckets, status=status)
    report["facet_evidence"] = gaps
    claims = {}
    for key, claim in study.get("claims", {}).items():
        buckets = {s: [] for s in ("supports", "contradicts", "null", "unclear")}
        for item in claim["evidence"]:
            buckets[item["stance"]].append(item)
        positions = [s for s in ("supports", "contradicts", "null") if buckets[s]]
        status = "mixed" if len(positions) > 1 else next(iter(positions), "unknown")
        claims[key] = dict(buckets, statement=claim["statement"], status=status)
    report["claim_map"] = claims
    report["counterevidence"] = {k: v["contradicts"] for k, v in claims.items()
                                 if v["contradicts"]}
    report["rubric"] = {}
    for name, prompt in RUBRIC.items():
        rating = study.get("rubric", {}).get(name, {
            "judgment": "unknown", "reason": "No sourced judgment supplied.", "claims": []})
        report["rubric"][name] = dict(rating, prompt=prompt)
    objections = []
    for sid, axes in matrix.items():
        for key in packet["facets"].keys() & axes.keys():
            relation = axes[key]["relation"]
            if relation in ("same", "different") and sid in gaps[key][
                    "same" if relation == "different" else "different"]:
                objections.append(f"Reconcile axis and facet for {sid} on {key}.")
    for ids in families:
        if len(ids) == 1:
            continue
        for facet in packet["facets"]:
            relations = {label for label in ("same", "different")
                         if set(ids).intersection(gaps[facet][label])}
            if len(relations) > 1:
                objections.append(f"Reconcile versions {', '.join(ids)} on {facet}.")
    if objections:
        report["blockers"].extend(sorted(objections))
        report["decision"] = "BLOCKED"
    decision = report["decision"]
    action = {
        "BLOCKED": "Resolve the listed evidence gaps before making a distinction.",
        "REPLICATION_ONLY": "Frame the matching design as reproduction. Report discrepancies.",
        "CANDIDATE_DELTA": "Challenge the listed differences against prior methods and supplements.",
        "INCONCLUSIVE": "Find an operationally comparable primary study.",
    }[decision]
    if report["full_matches"]:
        action += " Preserve the precedent in " + ", ".join(report["full_matches"]) + "."
    if report["counterevidence"]:
        action += " Address contrary findings for " + ", ".join(report["counterevidence"]) + "."
    if decision == "CANDIDATE_DELTA" and all(g["same"] for g in gaps.values()):
        action += " Every component has precedent. Examine only the combination."
    report["recommendation"] = {
        "action": action, "basis": {"matches": report["full_matches"],
                                    "comparisons": report["by_source"],
                                    "unresolved": report["blockers"]},
        "scope": "Human review required. Reproductions and null results retain value. "
                 "No inference of priority or authority to run or publish."}
    return report


def brief(packet):
    """Remove first-pass ratings and literature for a fresh search."""
    from . import validate
    from copy import deepcopy
    validate(packet)
    result = deepcopy(packet)
    for key in ("sources", "searches", "challenges", "gaps"):
        result[key] = []
    if "study" in result:
        result["study"].update(comparisons={}, claims={}, rubric={}, terms=[])
    return result


def challenge(first, second):
    """Compare two separately prepared reviews without overwriting either."""
    from . import assess
    check(brief(first) == brief(second), "different research brief")
    original, independent = assess(first), assess(second)
    check(original["input_sha256"] != independent["input_sha256"], "identical review")
    differences = []
    for facet, before in original["facet_evidence"].items():
        after = independent["facet_evidence"][facet]
        if before != after:
            differences.append({"facet": facet, "original": before, "second": after})
    # A reviewer may reuse local IDs for other papers or disagree on the same
    # passage without changing the broad facet label.
    changes = {}
    for key in ("sources", "searches", "challenges", "gaps"):
        if first[key] != second[key]:
            changes[key] = {"original": first[key], "second": second[key]}
    for key in ("comparison", "claim_map", "rubric"):
        if original[key] != independent[key]:
            changes[key] = {"original": original[key], "second": independent[key]}
    check(changes, "no independent evidence or assessment changes")
    return {"original": original, "second": independent, "disagreements": differences,
            "review_changes": changes,
            "instruction": "Inspect both source sets, contrary results and matching methods. "
                           "Record unresolved objections in challenges. Independence and "
                           "adjudication require human verification."}


def handoff(report, role):
    """Read-only views keyed by controller stage."""
    common = ("decision", "input_sha256", "blockers", "recommendation")
    sections = {
        "scout": ("families", "comparison", "facet_evidence", "rubric"),
        "assess": ("families", "comparison", "facet_evidence", "claim_map",
                   "counterevidence", "rubric"),
        "strategy": ("facet_evidence", "claim_map", "counterevidence", "rubric"),
    }
    check(isinstance(role, str) and role in sections, "role")
    tasks = {
        "scout": "Check primary passages, alternatives, search limits and missing controls.",
        "assess": "Challenge each distinction in a fresh review. Preserve contrary and null evidence.",
        "strategy": "Compare information gain and cost. State a stop rule and a useful null outcome.",
    }
    view = {key: report[key] for key in common + sections[role]}
    view.update(role=role, task=tasks[role], packet=report["packet"])
    if role == "scout":
        from .search import queries
        view["suggested_queries"] = queries(report["packet"])
    return view
