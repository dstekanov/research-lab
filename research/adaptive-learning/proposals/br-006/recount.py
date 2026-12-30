"""Offline inventory of the advisory input. No URL retrieval."""
import collections
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[2] / "reviews/br006-novelty"
s = json.loads((root / "search.json").read_text())
e = json.loads((root / "evidence.json").read_text())
ids = {r["id"] for r in e}
assert len(e) == len(ids) == len({r['url'] for r in e})
queries = {row[0] for row in s["queries"]}
assert len(queries) == len(s["queries"]) == len({row[2] for row in s["queries"]})
seen, urls, positions, matched = set(), set(), set(), set()
for q, p, url, pointer, label in s["hits"]:
    assert q in queries and (q, p) not in positions
    positions.add((q, p))
    urls.add(url)
    arxiv = re.search(r"\d{4}\.\d{5}", url)
    key = arxiv[0] if arxiv else url.replace("PMC13321185/pdf/", "PMC13321185/")
    assert label == ("repeat" if key in seen else "first")
    seen.add(key)
    if pointer in ids:
        matched.add(pointer)
print(len(queries), "queries,", len(s["reviewerQueries"]), "additional reviewer strings",
      sorted(queries - {q for q, p in positions}), "without rows")
print(len(positions), "positions,", len(urls), "URLs,", len(seen), "normalized keys")
print(len(matched), "linked IDs, absent pointers", sorted(ids - matched))
print(collections.Counter((r["group"], r["depth"]) for r in e))
print(sum("correction" in r for r in e), "linked correction")
print(sum(bool(re.search(r"v\d+$", r.get("read", ""))) for r in e), "versioned reads")
