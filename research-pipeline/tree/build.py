"""Derive a standalone tree and Markdown navigation from the reviewed public register."""

import argparse
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
REPO = "https://github.com/dstekanov/research-lab"
ID = r"[A-Z][A-Z0-9]*-[0-9]+[A-Z]*"
WORKFLOW = {"COMPLETE", "IN PROGRESS", "BLOCKED", "PROPOSED", "STOPPED"}
OUTCOME = {
    "PARTIAL REPRODUCTION",
    "REPRODUCED",
    "NOT REPRODUCED",
    "NEGATIVE",
    "POSITIVE",
    "INCONCLUSIVE",
    "OPEN QUESTION",
    "PRACTICAL STABILITY",
    "MATERIAL INFLATION",
    "MATERIAL ATTENUATION",
    "UNTESTED",
    "PENDING",
    "NULL",
}
REVIEW = {"READY", "PENDING", "CONCERN", "BLOCKED"}
DECISION = {"AWAITING OWNER", "BRANCHED", "AUTHORIZED", "CLOSED", "DEFERRED", "STOPPED"}
STAGES = {
    "Proposal",
    "Scout",
    "Plan",
    "Execution",
    "Extraction",
    "Audit",
    "Assessment",
    "Referee",
    "Ideas",
    "Strategy",
    "Write",
    "Check",
}
THREAD_KEYS = {
    "id",
    "title",
    "kind",
    "program",
    "parent",
    "stage",
    "workflow",
    "outcome",
    "review",
    "decision",
    "summary",
    "question",
    "open",
    "depends",
    "next",
    "evidence",
    "sources",
}
# Defense in depth. Only manually reviewed metadata enters this export.
PRIVATE = re.compile(
    r"(?i)(/users/|/home/|/tmp/|/var/|/private/|\b[a-z]:[\\/]|~/|\.\./|\.local\b|\.env\b|\.git/|"
    r"setup-local|localhost|127\.0\.0\.1|file:|\b(?:work|inputs|threads|exports|logs)/|"
    r"\b(?:agent log|agent_id|participant_id|subject_id|participant[ #]+\d+|sub-\d+|"
    r"session\.cookies|token=|authorization:|bearer |secret=|api[_-]?key|ghp_|sk-)|"
    r"\.(?:mat|zip|set|fdt|cookies|stderr|stdout|log)\b|[\w.-]+@[\w.-]+\.[a-z]{2,})"
)
EVENT = re.compile(
    rf"^- (\d{{4}}-\d{{2}}-\d{{2}})T[0-9:.]+(?:Z|\+00:00) · ({ID}) · (\d{{4}}) "
    r"(question|scout|plan|owner|execute|audit|assess|referee|ideas|strategy|write|check) · "
    r"(READY|CONCERN|BLOCKED|retry|approve|branch|stop|finish|write|revise|exploration|replication|confirmation)\b"
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def public_text(value):
    require(
        isinstance(value, str) and value.strip() and len(value) <= 1200,
        "Missing or oversized text",
    )
    require(not re.search(r"[\x00-\x1f<>|\[\]`]", value), "Unsafe markup")
    require(not PRIVATE.search(unquote(value)), "Possible private content")
    return value


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON key")
        result[key] = value
    return result


def validate(data):
    """Check graph structure, state combinations and allowlisted input fields."""
    require(
        set(data) == {"programs", "threads", "engineering"},
        "Unexpected register fields",
    )
    seen = set()
    for group, keys, pattern in [
        ("programs", {"id", "title"}, r"[a-z][a-z0-9-]*"),
        ("threads", THREAD_KEYS, ID),
        ("engineering", {"id", "title", "status", "path"}, ID),
    ]:
        require(isinstance(data[group], list), "Expected a list")
        for item in data[group]:
            require(set(item) == keys, f"Missing or unexpected fields in {group}")
            key = public_text(item["id"])
            require(
                re.fullmatch(pattern, key) and key not in seen,
                "Invalid or duplicate ID",
            )
            seen.add(key)
            public_text(item["title"])
    programs = {p["id"] for p in data["programs"]}
    nodes = {n["id"]: n for n in data["threads"]}
    require(
        programs and nodes and programs == {n["program"] for n in nodes.values()},
        "Unknown or empty program",
    )
    for p in data["engineering"]:
        require(p["status"] in WORKFLOW, "Invalid engineering status")
        require(
            re.fullmatch(
                r"research-pipeline/(?:[a-z0-9_-]+/)*[A-Za-z0-9_-]+\.md",
                public_text(p["path"]),
            ),
            "Invalid engineering path",
        )
    for n in nodes.values():
        for k in ("title", "kind", "question", "summary", "next"):
            public_text(n[k])
        for k in ("open", "depends", "evidence"):
            require(
                isinstance(n[k], list) and len(n[k]) == len(set(n[k])),
                f"Invalid {k} list",
            )
            for x in n[k]:
                public_text(x)
        for k, allowed in (
            ("workflow", WORKFLOW),
            ("review", REVIEW),
            ("decision", DECISION),
            ("stage", STAGES),
            ("outcome", OUTCOME),
        ):
            require(n[k] in allowed, f"Invalid {k} for {n['id']}")
        if n["parent"] is not None:
            require(
                n["parent"] in nodes and nodes[n["parent"]]["program"] == n["program"],
                "Invalid parent",
            )
        require(set(n["depends"]) <= nodes.keys(), "Unknown dependency")
        require(
            (n["workflow"] == "PROPOSED") == (n["stage"] == "Proposal"),
            "Inconsistent proposal stage",
        )
        if n["workflow"] == "PROPOSED":
            if n["parent"] and nodes[n["parent"]]["workflow"] == "COMPLETE":
                require(n["evidence"], "Missing proposal evidence")
            require(
                n["stage"] == "Proposal"
                and n["outcome"] == "UNTESTED"
                and n["review"] == "PENDING"
                and n["decision"] in {"AWAITING OWNER", "DEFERRED"},
                "A proposal cannot be presented as authorized or executed",
            )
        if n["workflow"] == "COMPLETE":
            require(
                n["stage"] in {"Strategy", "Check"}
                and n["review"] in {"READY", "CONCERN"}
                and n["outcome"] not in {"UNTESTED", "PENDING"},
                "Incomplete scientific record",
            )
            require(
                {"PLAN.md", "REFEREE.md", "STRATEGY.md"} <= set(n["evidence"])
                and any(x.endswith(".json") for x in n["evidence"]),
                "Missing evidence",
            )
        for name in n["evidence"]:
            require(
                re.fullmatch(r"[A-Za-z0-9_-]+\.(?:md|json|csv|html|svg)", name),
                "Invalid evidence filename",
            )
        require(isinstance(n["sources"], dict), "Sources must be named")
        for label, url in n["sources"].items():
            public_text(label)
            loc = urlsplit(public_text(url))
            require(
                loc.scheme == "https"
                and re.fullmatch(r"[a-z0-9.-]+\.[a-z]{2,}", loc.netloc)
                and not re.search(r"[\s\\]", url),
                "Invalid source link",
            )
    visited = set()

    def walk(key, trail):
        require(key not in trail, "Cycle in parents or dependencies")
        if key not in visited:
            n = nodes[key]
            for ref in [n["parent"], *n["depends"]]:
                if ref:
                    walk(ref, trail | {key})
            visited.add(key)

    for key in nodes:
        walk(key, set())


def git(*args, root=ROOT):
    return subprocess.check_output(["git", *args], cwd=root, text=True).strip()


def committed(root, path):
    """Reject untracked, private, linked, empty, absent or uncommitted targets."""
    file = root / path
    require(
        file.is_file() and file.resolve() == file and file.stat().st_size,
        f"Broken link: {path}",
    )
    require(
        not git("status", "--porcelain", "--", path, root=root),
        f"Commit changes first: {path}",
    )
    sha = git("log", "-1", "--format=%H", "--", path, root=root)
    require(re.fullmatch("[0-9a-f]{40}", sha), f"Missing Git evidence: {path}")
    return sha


def history(lines, ids):
    """Parse only an event's public date, thread, number, role and state."""
    events = {}
    for line in lines:
        m = EVENT.match(line)
        if not m or m[2] not in ids:
            continue
        day, key, number, role, state = m.groups()
        event = dict(day=day, id=key, number=number, role=role, state=state)
        require(
            events.get((key, number), event) == event,
            "Conflicting event in the public log",
        )
        events[key, number] = event
    return sorted(
        events.values(), key=lambda e: (e["day"], e["id"], e["number"]), reverse=True
    )


def check_findings(n, result):
    """Check verdicts when the aggregate file exposes a decision or printed targets."""
    require(result, "Empty machine-readable evidence")
    if not isinstance(result, dict):
        return
    decision = result.get("paired", {}).get("decision")
    if decision:
        require(
            decision.upper() == n["outcome"], "Outcome differs from paired decision"
        )
    if n["kind"] == "Reproduction" and "comparison" in result:
        checks = [
            metric["within"]
            for group in result["comparison"].values()
            for metric in group.values()
        ]
        if any(checks) and not all(checks):
            require(n["outcome"] == "PARTIAL REPRODUCTION", "Mixed publication checks")


def load(root=ROOT):
    data = json.loads(
        (root / "research/records.json").read_text(), object_pairs_hook=unique_keys
    )
    validate(data)
    for path in ("research/PROTOCOL.md", "research-pipeline/tree/README.md"):
        require((root / path).is_file(), f"Broken link: {path}")
    nodes = {n["id"]: n for n in data["threads"]}
    for p in data["programs"]:
        area = f"research/{p['id']}"
        require((root / area / "00-home/index.md").is_file(), "Broken area index link")
        ids = {k for k, n in nodes.items() if n["program"] == p["id"]}
        p["events"] = history((root / area / "log.md").read_text().splitlines(), ids)
        for folder in sorted((root / area / "experiments").glob("*/PLAN.md")):
            require(
                folder.parent.name.upper() in ids,
                "Frozen experiment absent from register",
            )
    for item in data["engineering"]:
        item["sha"] = committed(root, item["path"])
    for n in nodes.values():
        original = n["id"]
        proposal = n["workflow"] == "PROPOSED"
        base = f"research/{n['program']}/experiments/"
        if proposal:
            require(
                not (root / base / original.lower()).exists(),
                "Proposed study already has an experiment",
            )
        folder = base + ((n["parent"] if proposal else original) or original).lower()
        n["folder"] = folder
        n["commits"] = {
            name: committed(root, f"{folder}/{name}") for name in n["evidence"]
        }
        if "PLAN.md" in n["commits"] and not proposal:
            first = git(
                "log",
                "--diff-filter=A",
                "--format=%H",
                "--",
                folder + "/PLAN.md",
                root=root,
            )
            require(
                n["commits"]["PLAN.md"] == first,
                "Frozen plan changed since registration",
            )
        if n["workflow"] == "COMPLETE":
            require(
                original in (root / folder / "PLAN.md").read_text(),
                "Study ID missing from plan",
            )
            if (root / folder / "results.json").exists():
                require(
                    "results.json" in n["evidence"], "Results absent from evidence list"
                )
            referee = (root / folder / "REFEREE.md").read_text().strip().splitlines()
            require(n["review"] in referee[:5], "Review differs from referee ruling")
            for name in n["evidence"]:
                if name.endswith(".json"):
                    check_findings(n, json.loads((root / folder / name).read_text()))
    return data


def markdown(data):
    lines = [
        "# Research programs",
        "",
        "[Interactive research tree](../docs/index.html) · [Protocol](PROTOCOL.md) · [Public register](records.json)",
        "",
        "Workflow, scientific outcome, referee ruling and owner decision are separate. A proposed branch has no execution authority.",
    ]
    for p in data["programs"]:
        lines.extend(
            [
                "",
                "## " + p["title"],
                "",
                f"[Area index]({p['id']}/00-home/index.md) · [Public log]({p['id']}/log.md)",
                "",
                "| Thread | Parent | Question | Workflow | Outcome | Review | Decision |",
                "|---|---|---|---|---|---|---|",
            ]
        )
        for n in data["threads"]:
            if n["program"] == p["id"]:
                label = n["id"]
                if n["evidence"]:
                    label = f"[{label}]({n['folder'].removeprefix('research/')}/{n['evidence'][0]})"
                row = [
                    label,
                    n["parent"] or "—",
                    n["question"],
                    n["workflow"],
                    n["outcome"],
                    n["review"],
                    n["decision"],
                ]
                lines.append("| " + " | ".join(row) + " |")
    lines.extend(["", "## Engineering", ""])
    for e in data["engineering"]:
        lines.append(f"- [{e['id']} · {e['title']}](../{e['path']}) · {e['status']}")
    lines.extend(
        [
            "",
            "Generated by [the tree builder](../research-pipeline/tree/README.md) from reviewed public records.",
            "",
        ]
    )
    return "\n".join(lines)


def outputs(data):
    template = (HERE / "template.html").read_text()
    require(template.count("@@DATA@@") == 1, "Invalid template")
    payload = json.dumps(
        {"repo": REPO, **data},
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    page = template.replace("@@DATA@@", payload.replace("<", r"\u003c"))
    return {"docs/index.html": page, "research/README.md": markdown(data)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Fail on stale files without writing"
    )
    args = parser.parse_args()
    require(
        git("rev-parse", "--is-shallow-repository") == "false",
        "Full Git history required",
    )
    data = load()
    for path, content in outputs(data).items():
        file = ROOT / path
        if args.check:
            require(
                file.is_file() and file.read_bytes() == content.encode(),
                f"Stale output: {path}",
            )
        else:
            file.parent.mkdir(exist_ok=True)
            file.write_bytes(content.encode())
        print(("Checked " if args.check else "Built ") + path)


if __name__ == "__main__":
    try:
        main()
    except (KeyError, TypeError, ValueError, OSError) as error:
        raise SystemExit(str(error))
