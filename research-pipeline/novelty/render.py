"""Render untrusted public prose as literal text in both views."""

import html
import textwrap


def sections(report):
    packet = report["packet"]
    yield "Research review", [packet["id"], packet["as_of"], report["decision"],
                              packet["question"], packet["proposal"],
                              report["recommendation"]["action"],
                              report["recommendation"]["scope"], report["input_sha256"]]
    yield "Search and uncertainty", [
        "Scoped review only. Missing evidence remains unknown.",
        *(f"{s['date']} | {s['index']} | {s['query']} | {s['status']} | "
          f"{s['limits']} | {', '.join(s['records'])}" for s in packet["searches"]),
        *report["blockers"]]
    yield "Proposal", [f"{axis} | {value or 'unknown'}"
                       for axis, value in report["comparison"]["proposed"].items()]
    yield "Work families", [", ".join(ids) for ids in report["families"]]
    for source in packet["sources"]:
        sid = source["id"]
        rows = [f"{sid} | {source['title']} ({source['year']}) | {source['access']}",
                source["url"], source["finding"]]
        for cells in (report["comparison"]["sources"][sid], source["comparisons"]):
            for key, cell in cells.items():
                rows.append(" | ".join([key, cell["relation"]] +
                                       [cell[k] for k in ("summary", "locator", "reason")
                                        if k in cell]))
        yield "Comparator", rows
    yield "Possible gaps", [
        f"{key} | {packet['facets'][key]} | {row['status']} | "
        f"same {row['same']} | different {row['different']} | unknown {row['unknown']}"
        for key, row in report["facet_evidence"].items()]
    for key, claim in report["claim_map"].items():
        rows = [f"{key} | {claim['statement']} | {claim['status']}"]
        for stance in ("contradicts", "null", "supports", "unclear"):
            for e in claim[stance]:
                rows.append(f"{stance} | {e['source']} | {e['locator']} | {e['reason']}")
        yield "Claim and evidence", rows
    yield "Rubric", [f"{name} | {r['prompt']} | {r['judgment']} | {r['reason']} | "
                     f"{', '.join(r['claims'])}" for name, r in report["rubric"].items()]
    issues = []
    for item in packet["challenges"]:
        ruling = item["resolution"]
        outcome = "open" if ruling is None else " | ".join(
            ruling[k] for k in ("source", "locator", "relation", "reason"))
        issues.append(f"{item['source']} | {item['facet']} | {item['objection']} | {outcome}")
    yield "Challenges", issues or ["No challenge recorded. Reviewer independence unknown."]


def render(report, fmt):
    if fmt == "html":
        return ('<!doctype html><meta charset="utf-8"><title>Research review</title>'
                '<style>body{max-width:75ch;margin:auto;font:17px/1.5 system-ui;'
                'overflow-wrap:anywhere}h2{color:#165854}</style>' +
                "".join(f"<h2>{title}</h2>" + "".join(f"<p>{html.escape(s)}</p>" for s in rows)
                        for title, rows in sections(report)))
    if fmt != "markdown":
        raise ValueError("invalid format")
    return "\n\n".join(f"## {title}\n\n" + "\n\n".join(
        textwrap.fill(s, width=96, initial_indent="    ", subsequent_indent="    ",
                      break_long_words=False, break_on_hyphens=False) for s in rows)
        for title, rows in sections(report))
