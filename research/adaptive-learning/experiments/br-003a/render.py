"""Render the local literature report from checked review records."""
import argparse
from html import escape

from verify import HERE, output, read, verify

QUESTIONS = [
    "Human adaptation", "Latent causes", "Hidden change", "Memory conflicts",
    "When to revise", "Learning a policy", "Consolidation", "Recovery",
    "Benchmarks", "Open questions", "Autonomous belief revision",
]
FOCUS = ["S64", "S71", "S72", "S30", "S09", "S26", "S10", "S24"]


def entry(r):
    terms = [
        ("Authors", "authors"), ("Record", "publication_type"), ("Question", "question"),
        ("Population", "population"), ("Data", "dataset"), ("Assumptions", "assumptions"),
        ("Context", "context"), ("Memory", "memory"), ("Update", "update"),
        ("Agency", "agency"), ("Controls", "controls"), ("Measures", "metrics"),
        ("Finding", "finding"), ("Limitation", "limitation"), ("Design implication", "relevance"),
        ("RQ11", "rq11"), ("Availability", "availability"), ("Locator", "location"),
    ]
    evidence = "".join(
        f'<dt>{label}</dt><dd>{escape(r[key])}</dd>' for label, key in terms
    )
    k = r["id"]
    return f"""<details id="{k}" data-rq="{r['rq']}" data-depth="{r['verification']}">
<summary><span>{k} · {r['year']} · {r['verification']}</span>{escape(r['title'])}</summary>
<dl>{evidence}</dl>
<a href="{escape(r['url'])}">Read source · {escape(r['identifier'])}</a></details>"""


def main(check):
    rows = verify()
    counts = read("coverage.json")
    rows.sort(key=lambda r: FOCUS.index(r["id"]) if r["id"] in FOCUS else len(FOCUS))
    filters = "".join(
        f'<option value="RQ{i}">RQ{i} · {q}</option>' for i, q in enumerate(QUESTIONS, 1)
    )
    parts = {
        "included": counts["included"],
        "deep": counts["verification"]["methods and results"],
        "abstract": counts["verification"]["abstract"],
        "priority": counts["by_question"]["RQ11"],
        "filters": filters,
        "entries": "\n".join(entry(r) for r in rows),
    }
    html = (HERE / "template.html.in").read_text(encoding="utf-8")
    for key, value in parts.items():
        html = html.replace("{{" + key + "}}", str(value))
    output("report.html", html.encode(), not check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    main(parser.parse_args().check)
