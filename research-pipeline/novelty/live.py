"""Opt-in Crossref public metadata only. Never send a review packet."""

import http.client
import json
from contextlib import closing
from urllib.parse import urlencode, quote

from .schema import check, loads, text
from .search import groups, metadata

DOI = "10.7554/eLife.46975"


def verify(payload):
    if not isinstance(payload, dict) or payload.get("status") != "ok":
        return False
    work = payload.get("message")
    return (isinstance(work, dict) and isinstance(work.get("DOI"), str)
            and work["DOI"].lower() == DOI.lower()
            and work.get("type") == "journal-article")


def request(path):
    with closing(http.client.HTTPSConnection("api.crossref.org", timeout=10)) as conn:
        conn.request("GET", path, headers={"Accept": "application/json"})
        with conn.getresponse() as response:
            check(response.status == 200, "Crossref status")
            return loads(response.read(1_000_001))


def candidates(query, fetch=request):
    text(query, "public query")
    check(len(query) <= 300, "query length")
    payload = fetch("/works?" + urlencode({
        "query.bibliographic": query, "rows": 20, "select": "DOI,title,relation"}))
    check(isinstance(payload, dict) and payload.get("status") == "ok"
          and isinstance(payload.get("message"), dict), "Crossref response")
    items = payload["message"].get("items")
    check(isinstance(items, list) and len(items) <= 20, "Crossref items")
    rows = []
    for item in items:
        check(isinstance(item, dict), "work")
        titles, doi = item.get("title"), item.get("DOI")
        check(isinstance(titles, list) and titles, "title")
        text(doi, "DOI")
        row = {"id": f"CR{len(rows)+1}", "title": titles[0],
               "url": "https://doi.org/" + quote(doi, safe="/"), "dois": [doi]}
        relations = item.get("relation", {})
        check(isinstance(relations, dict), "relations")
        for key in ("is-preprint-of", "has-preprint", "is-version-of", "has-version"):
            links = relations.get(key, [])
            check(isinstance(links, list), "links")
            for link in links:
                check(isinstance(link, dict), "link")
                if link.get("id-type") == "doi":
                    row["dois"].append(link.get("id"))
        metadata(row)
        rows.append(row)
    return {"query": query, "index": "Crossref", "status": "limited",
            "limits": "First 20 metadata hits only. Verify versions, dates and passages.",
            "catalog": rows, "families": groups(rows)}


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query")
    args = parser.parse_args()
    try:
        if args.query is not None:
            print(json.dumps(candidates(args.query), indent=2))
        else:
            check(verify(request("/works/" + DOI)), "metadata mismatch")
            print("Crossref article DOI matched. Passage review remains required.")
    except (OSError, http.client.HTTPException, ValueError, RecursionError):
        raise SystemExit("Crossref unavailable or invalid response") from None


if __name__ == "__main__":
    main()
