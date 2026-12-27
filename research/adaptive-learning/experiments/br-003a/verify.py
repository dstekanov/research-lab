"""Check the curated BR-003A record, or regenerate tables with --write."""
import argparse
import collections
import csv
import hashlib
import io
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
FIELDS = """id title authors year identifier url publication_type peer_review question
population dataset assumptions context memory update agency controls metrics finding
limitation availability relevance location verification rq rq11 sha256""".split()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def output(name, data, write):
    target = HERE / name
    if write:
        target.write_bytes(data)
    require(target.read_bytes() == data, f"Stale derivative {name}")


def verify(write=False, cache=None):
    rows = read("EVIDENCE-MATRIX.json")
    sources = read("SOURCES.json")
    excluded = read("SCREENING.json")
    ids, titles, identifiers = set(), set(), set()
    depths, tags = collections.Counter(), collections.Counter()
    for r in rows:
        key = r["id"]
        require(set(r) == set(FIELDS) and all(str(v).strip() and v for v in r.values()), key)
        require(re.fullmatch(r"S[0-9]{2}", key) and key not in ids, key)
        ids.add(key)
        title = re.sub(r"\W", "", r["title"].lower())
        ident = re.sub(r"v\d+$", "", r["identifier"]).lower()
        require(title not in titles and ident not in identifiers, key)
        titles.add(title)
        identifiers.add(ident)
        require(1900 < r["year"] <= 2026, key)
        expected = {
            "arxiv": "https://arxiv.org/abs/" + r["identifier"].split(":")[-1],
            "acl": "https://aclanthology.org/" + r["identifier"].split(":")[-1] + "/",
        }.get(ident.split(":")[0], "https://doi.org/" + r["identifier"])
        require(expected == r["url"], key)
        links = sources[key]
        for ref in [links["primary"], *links["support"]]:
            url = urlsplit(ref["url"])
            require(url.scheme == "https" and url.hostname and not url.username, key)
            require(re.fullmatch("[0-9a-f]{64}", ref["sha256"]), key)
        require(links["primary"]["sha256"] == r["sha256"], key)
        if cache:
            file = cache / key
            require(hashlib.sha256(file.read_bytes()).hexdigest() == r["sha256"], key)
        depth = r["verification"]
        require(depth in {"abstract", "methods and results"}, key)
        require((depth == "abstract") == r["location"].startswith("Abstract"), key)
        depths[depth] += 1
        rq = r["rq"].split()
        require(len(rq) == len(set(rq)), key)
        tags.update(rq)
    require(set(sources) == ids, "orphan source")
    labels = [f"RQ{i}" for i in range(1, 12)]
    require(set(tags) == set(labels), "missing or invalid research question")
    for x in excluded:
        require(x["reason"] and x["url"].startswith("https://"), "missing disposition")
        require(x["status"] in {"merged", "excluded", "triage"}, "unknown decision")
        if x["status"] == "merged":
            require(x["into"] in ids, "unknown duplicate target")
    counts = dict(included=len(rows), verification=dict(depths),
                  by_question={k: tags[k] for k in labels},
                  other_records=dict(collections.Counter(x["status"] for x in excluded)))
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    output("EVIDENCE-MATRIX.csv", buf.getvalue().encode(), write)
    output("coverage.json", (json.dumps(counts, indent=2) + "\n").encode(), write)
    print(json.dumps(counts))
    return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    cli.add_argument("--cache", type=Path, help="Directory of raw primary responses named S01, S02, etc.")
    options = cli.parse_args()
    verify(options.write, options.cache)
