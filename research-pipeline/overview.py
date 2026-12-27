"""Build the dated, self-contained five-workstream technical report."""
import argparse
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUDIES = ROOT / "research/adaptive-learning/experiments"
OUTPUT = ROOT / "docs/report.html"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def render():
    study = STUDIES / "br-003a"
    rows = {x["id"]: x for x in read(study / "EVIDENCE-MATRIX.json")}
    coverage = read(study / "coverage.json")
    sweep = read(STUDIES / "br-002/results.json")
    delta = sweep["paired"]
    a, b = (sweep[k]["interaction"]["mean"] for k in "AB")
    lower, upper = delta["ci95"]
    audit = read(study / "source-audit.json")["sources"]
    verified = {x["id"] for x in audit}
    for x in audit:
        if x["sha256"] != rows[x["id"]]["sha256"]:
            raise ValueError("Review new source version " + x["id"])
    panel = []
    for sid, label, detail in (
        ("S71", "DejaVuBench", "The file instructions tell the agent to check notes again, repair errors and separate lasting knowledge from task state."),
        ("S64", "ScrambleToolBench", "Timeouts and remapping already coexist. Each step receives structured state, and a timeout carries its own signal."),
        ("S26", "PAST-Bench", "The persistence control also takes away information. A gain can reflect access to earlier facts."),
        ("S09", "AdaExploreBench", "The event is hidden. The system still describes possible change, timing constraints and how to probe."),
    ):
        if sid not in verified:
            raise ValueError("Missing independent check")
        row = rows[sid]
        panel.append(f'<details><summary>{sid} &nbsp; {label}</summary><p>{detail}</p>'
                     f'<a href="{escape(row["url"])}">{escape(row["location"])}</a></details>')
    manifest = read(ROOT / "research-pipeline/discovery/BR-001.json")["search"]
    mirror = next(x for x in manifest["candidates"] if x["provider"] == "zenodo" and x["pins_agree"])
    plot = (STUDIES / "br-002/shift.svg").read_text().strip()
    path = "../research/adaptive-learning/experiments"
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none';style-src 'unsafe-inline'">
<title>When should a rule change? · Research lab</title>
<style>
:root{{--ink:#172f2c;--muted:#50645e;--line:#c8d9d3;--pine:#006653;--paper:#f7f8f5}}
*{{box-sizing:border-box}}body{{font:17px/1.55 system-ui,sans-serif;margin:0;color:var(--ink);background:var(--paper)}}
main{{width:min(1100px,92%);margin:auto}}nav,footer{{display:flex;align-items:center;justify-content:space-between;
gap:1em;flex-wrap:wrap;padding:23px 0;font-size:14px}}a{{color:var(--pine);text-underline-offset:4px}}
nav{{border-bottom:1px solid var(--ink)}}h1,h2,h3,p{{margin:0 0 .7em}}h1,h2,h3{{font-family:Georgia,serif;line-height:1.08;font-weight:normal;letter-spacing:-.035em}}
h1{{font-size:clamp(43px,6.9vw,84px);margin:.18em 0 .32em}}h2{{font-size:clamp(30px,4vw,47px)}}h3{{font-size:28px}}
header{{padding:48px 0 32px}}header p{{max-width:780px;font-size:clamp(19px,2vw,24px);color:var(--muted)}}
small{{display:block;font:650 12px/1.6 ui-monospace,monospace;letter-spacing:.09em;color:var(--pine);text-transform:uppercase;margin-bottom:12px}}
article,section{{border-top:1px solid var(--line);padding:36px 0}}.pair{{display:grid;grid-template-columns:1fr 1fr;gap:4%}}
.compare{{background:#123f38;color:white;padding:clamp(20px,3vw,35px);border-radius:14px}}
.compare small{{color:#b7e3d6}}.cond{{display:grid;grid-template-columns:35px 1fr;padding:.85em 0;border-top:1px solid #61807a}}
.cond b{{font:italic 25px Georgia,serif}}.cond strong{{display:block}}.cond span{{color:#dcece5;font-size:15px}}
.highlight{{background:#c7f0d6;color:#0a4339;border-radius:6px;margin:0 -12px;padding:.85em 12px}}
.highlight span{{color:#114f43}}details{{border-top:1px solid var(--line);padding:.8em 0}}details p{{margin:.7em 0}}
summary{{font-weight:570;cursor:pointer}}summary:hover{{color:#006653}}details a,figcaption,footer{{font-size:14px;color:var(--muted)}}
figure{{margin:0;align-self:center;background:white;padding:18px;border:1px solid var(--line);border-radius:12px}}svg{{display:block;width:100%;margin-bottom:.5em}}
.three{{display:grid;grid-template-columns:repeat(3,1fr);gap:34px}}.three p{{font-size:16px}}footer{{border-top:1px solid var(--line)}}
@media(max-width:780px){{.pair,.three{{grid-template-columns:1fr;gap:26px}}header{{padding:31px 0 18px}}section,article{{padding:26px 0}}}}
@media print{{summary{{break-after:avoid}}.compare{{print-color-adjust:exact}}figure,.cond{{break-inside:avoid}}}}
</style>
<main><nav><strong>Research lab &nbsp; / &nbsp; Adaptive learning</strong><a href="index.html">Explore research tree ↗</a></nav>
<header><small>Technical review &nbsp;·&nbsp; 27 December 2026 UTC</small><h1>When should a rule change?</h1>
<p>A single surprise can be a fluke or the start of a new pattern. What could show that an agent learns the difference from experience?</p></header>
<article class="pair"><div><small>BR-003A &nbsp; / &nbsp; RQ11 · Primary question</small>
<h2>What does the agent do without a hint?</h2>
<p>Existing work already shows agents updating files, recovering old information and reacting to changing rules. The remaining question is whether self-directed memory use helps when the prompt offers no strategy and the comparison has access to the same observations.</p>
<p>We retained <strong>{coverage["included"]} works</strong>, inspected {coverage["verification"]["methods and results"]} beyond the abstract and independently checked {len(audit)} PDFs. Expand a precedent to see why it matters.</p>
{''.join(panel)}
<p><a href="{path}/br-003a/report.html">Read the review</a> &nbsp; <a href="{path}/br-003a/EVIDENCE-MATRIX.csv">Evidence CSV</a></p></div>
<div class="compare"><small>BR-003B &nbsp; / &nbsp; Proposed only</small><h3>One test, four conditions</h3>
<div class="cond"><b>A</b><span><strong>Programmed rule</strong>A fixed policy directs revision.</span></div>
<div class="cond"><b>B</b><span><strong>Explicit instructions</strong>The prompt teaches a strategy.</span></div>
<div class="cond highlight"><b>C</b><span><strong>Neutral tools · Primary</strong>Only the task and ordinary read and write capabilities. The agent chooses what to do.</span></div>
<div class="cond"><b>D</b><span><strong>Matched evidence</strong>The same observations are accessible without a persistent agent notebook.</span></div>
<p>Give two streams the same start. Only later observations separate an isolated error from a lasting change. Compare both premature updates and missed changes.</p>
<span>Owner decision pending. No new agent experiment ran.</span></div></article>
<section class="pair"><div><small>BR-002 &nbsp; / &nbsp; Exploratory sensitivity</small><h2>The direction held. The estimate changed.</h2>
<p>Restoring {sweep["counts"]["after_oddball"]:,} updates after outliers reduced the interaction from <strong>{a:.5f}</strong> to <strong>{b:.5f}</strong> in the same {delta["n"]} people. Excluding those updates made the estimate {delta["percent_of_B"]:.2f}% larger relative to restoration.</p>
<p>The change exceeds zero, but its interval crosses the exploratory +0.07 threshold suggested after BR-001. Practical importance remains uncertain. Report both estimates.</p>
<a href="{path}/br-002/report.html">Inspect the paired analysis</a></div>
<figure>{plot}<figcaption>Original minus restored, +{delta["mean"]:.5f} (95% CI {lower:.5f} to {upper:.5f}). Two calculations agree. None of the {sweep["controls"]["n"]} count-matched random deletions moved the mean as far. These draws reuse the same participants.</figcaption></figure></section>
<section class="three">
<div><small>RP-15 / Dataset discovery</small><h3>Find the same file</h3><p>The DOI search found Zenodo {mirror["record"]}. File metadata matched the verified local archive. A shared DOI alone cannot prove file identity.</p><a href="../research-pipeline/discovery/BR-001.json">Search evidence</a></div>
<div><small>RP-16 / Novelty review</small><h3>Challenge the claim</h3><p>BR-001 repeats a published analysis. BR-002 quantifies its sensitivity. RQ11 has close precedents and an unresolved comparison. Priority remains unproven.</p><a href="../research-pipeline/novelty/README.md">Review workflow</a></div>
<div><small>RP-17 / Research tree</small><h3>Follow the decision</h3><p>A finished review can still leave a scientific question open. Explore the branches, dated history, plans, evidence, reviewer concerns and next decisions.</p><a href="index.html">Open interactive tree</a></div>
</section><footer>Codex-assisted technical records · No independent human peer review
<a href="../research/adaptive-learning/sessions/2026-12-27.md">Verification and limitations</a></footer></main></html>
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    content = render().encode()
    if args.check:
        if OUTPUT.read_bytes() != content:
            raise SystemExit("Stale overview")
    else:
        OUTPUT.write_bytes(content)
