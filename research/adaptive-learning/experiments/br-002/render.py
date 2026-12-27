"""Render BR-002 aggregate plots and a self-contained English technical report."""

import json
from collections import Counter
from pathlib import Path
from string import Template

HERE = Path(__file__).resolve().parent
GREEN, INK, MUTED, RUST = "#0b6559", "#162f2a", "#415b56", "#a44020"


def label(x, y, s, anchor="middle", color=MUTED, size=17, bold=False):
    return (
        f'<text x="{x:.2f}" y="{y}" fill="{color}" font-size="{size}" '
        f'font-weight="{650 if bold else 450}" text-anchor="{anchor}">{s}</text>'
    )


def line(x1, y1, x2, y2, color, width=1, dash="none"):
    return (
        f'<line x1="{x1:.2f}" y1="{y1}" x2="{x2:.2f}" y2="{y2}" '
        f'stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>'
    )


def canvas(name, title, desc, height, parts):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 {height}" role="img" '
        f'aria-labelledby="{name}-t {name}-d" font-family="system-ui,sans-serif">\n'
        f'<title id="{name}-t">{title}</title><desc id="{name}-d">{desc}</desc>\n'
        + "\n".join(parts)
        + "\n</svg>"
    )


def interval(x, y, row, color):
    lo, hi = map(x, row["ci95"])
    return [
        line(lo, y, hi, y, color, 4),
        line(lo, y - 8, lo, y + 8, color, 2),
        line(hi, y - 8, hi, y + 8, color, 2),
        f'<circle cx="{x(row["mean"]):.2f}" cy="{y}" r="8" fill="{color}" stroke="white" stroke-width="2"/>',
    ]


def shift(d):
    pair = d["paired"]
    margin = pair["margin"]

    def x(v):
        return 270 + v * 2500

    parts = [
        f'<rect x="{x(-margin)}" y="46" width="{x(margin) - x(-margin)}" height="97" fill="#e4f1eb"/>',
        label(270, 27, "Exploratory range", color=GREEN, bold=True),
        line(20, 143, 520, 143, MUTED),
        line(x(0), 46, x(0), 143, MUTED, 1.5),
    ]
    for value in [-margin, margin]:
        parts.extend(
            [
                line(x(value), 46, x(value), 143, RUST, 2, "5 4"),
                label(x(value), 169, f"{value:+.2f}".replace("-", "−"), color=RUST),
            ]
        )
    parts.extend(
        [
            label(x(0), 169, "0"),
            label(
                x(pair["mean"]) - 10,
                79,
                f"{pair['mean']:+.4f}",
                color=INK,
                bold=True,
                size=20,
            ),
        ]
    )
    parts.extend(interval(x, 104, pair, INK))
    return canvas(
        "shift",
        "Paired estimate relative to the exploratory margin",
        "The confidence interval clears zero and extends just beyond the upper margin.",
        186,
        parts,
    )


def estimates(d):
    def x(v):
        return 51 + 472 * (v + 0.5) / 1.5

    parts = []
    for value in [-0.5, 0, 0.5, 1.0]:
        parts.extend(
            [
                line(
                    x(value), 10, x(value), 310, MUTED if value == 0 else "#d7e3df", 1.5
                ),
                label(x(value), 335, f"{value:g}".replace("-", "−")),
            ]
        )
    rows = [
        ("interaction", "Interaction"),
        ("changepoint", "Changepoint"),
        ("oddball", "Oddball"),
    ]
    for i, (key, title) in enumerate(rows):
        y = 51 + i * 103
        parts.append(label(61, y - 22, title, "start", INK, 17, True))
        for j, (arm, color) in enumerate([("A", GREEN), ("B", RUST)]):
            row = d[arm][key]
            h = y + 31 * j
            parts.extend(interval(x, h, row, color))
            parts.append(label(13, h + 6, arm, "start", color, 18, True))
            anchor = "end" if key == "interaction" else "start"
            edge = x(row["ci95"][0]) - 14 if anchor == "end" else x(row["ci95"][1]) + 14
            parts.append(
                label(
                    edge,
                    h + 6,
                    f"{row['mean']:.4f}".replace("-", "−"),
                    anchor,
                    color,
                    17,
                    True,
                )
            )
    # Keep gridlines from crossing numbers and minus signs.
    parts = [
        part.replace(
            "<text ", '<text paint-order="stroke" stroke="white" stroke-width="5" '
        )
        for part in parts
    ]
    return canvas(
        "arms",
        "Interaction and context estimates",
        "Both interaction estimates are positive. The oddball slope moves toward zero when restored rows are included.",
        350,
        parts,
    )


def reference(d):
    values = d["controls"]["mean_differences"]
    observed = d["paired"]["mean"]

    def x(v):
        return 22 + (v + 0.025) * 5750

    # Fixed-width bins centered on multiples of 0.002. Each dot is one mask.
    bins = Counter(round(v / 0.002) for v in values)
    top = 64
    base = top + 11 * max(bins.values())
    parts = [
        line(22, base, 516, base, MUTED),
        line(x(0), top, x(0), base, "#96aca4", 1.3),
        label(x(0), 30, "Matched deletions", color=GREEN, bold=True),
        label(x(observed), 30, "Observed", color=RUST, bold=True),
        label(x(observed), 54, f"{observed:+.4f}", color=RUST, bold=True),
        line(x(observed), 65, x(observed), base, RUST, 2.8),
        f'<circle cx="{x(observed):.2f}" cy="{base}" r="6" fill="{RUST}"/>',
    ]
    for value in [-0.02, 0, 0.02, 0.04, 0.06]:
        parts.append(
            label(
                x(value), base + 28, f"{value:.2f}".replace("-", "−") if value else "0"
            )
        )
    for index, n in sorted(bins.items()):
        for i in range(n):
            parts.append(
                f'<circle cx="{x(index * 0.002):.2f}" cy="{base - 7 - i * 11}" r="4.6" fill="{GREEN}"/>'
            )
    return canvas(
        "masks",
        "Matched random deletions compared with the observed shift",
        "The observed A minus B shift exceeds the magnitude of all 100 random shifts.",
        base + 45,
        parts,
    )


def generate(d):
    a, b, p, c = d["A"], d["B"], d["paired"], d["controls"]
    if p["decision"] != "inconclusive" or c["absolute_tail_count"] != 0:
        raise ValueError("Review narrative before replacing results")

    def estimate(row):
        lo, hi = row["ci95"]
        return (
            f"<td>{row['mean']:.4f}<small>{lo:.4f} to {hi:.4f}</small></td>"
        ).replace("-", "−")

    rows = "".join(
        f'<tr><th scope="row">{name}</th>'
        + estimate(a[key])
        + estimate(b[key])
        + "</tr>"
        for name, key in [
            ("Interaction", "interaction"),
            ("Change&shy;point", "changepoint"),
            ("Oddball", "oddball"),
        ]
    )
    plots = dict(shift=shift(d), estimates=estimates(d), controls=reference(d))
    report = Template(
        (HERE / "template.html.in").read_text(encoding="utf-8")
    ).substitute(
        **plots,
        rows=rows,
        delta=f"{p['mean']:+.4f}",
        pct=f"{p['percent_of_B']:.2f}",
        lo=f"{p['ci95'][0]:.4f}",
        hi=f"{p['ci95'][1]:.4f}",
        median=f"{p['median']:.5f}",
        sd=f"{p['sd']:.5f}",
        sem=f"{p['sem']:.5f}",
        t=f"{p['t']:.3f}",
        p=f"{p['p']:.3g}",
        dz=f"{p['dz']:.3f}",
        cohort=d["counts"]["participants"],
        positive=p["positive"],
        negative=p["negative"],
        same=p["same_sign"],
        low=f"{p['leave_one_out']['min']:.5f}",
        high=f"{p['leave_one_out']['max']:.5f}",
        max_shift=f"{p['leave_one_out']['max_change']:.5f}",
        cmean=f"{c['mean']:.5f}",
        csd=f"{c['sd']:.5f}",
        mcse=f"{c['mcse']:.5f}",
        clo=f"{c['quantiles'][0]:.5f}".replace("-", "−"),
        chi=f"{c['quantiles'][2]:.5f}",
        upper=f"{100 * c['exact_ci95'][1]:.2f}",
        post=f"{b['dispersion']['restored']:.5f}",
        other=f"{b['dispersion']['other_oddball']:.5f}",
        before=f"{a['dispersion']['all']:.5f}",
        after=f"{b['dispersion']['all']:.5f}",
        sample=f"{d['counts']['rows']:,}",
        eligible=f"{d['counts']['B']['retained']:,}",
        terminal=d["counts"]["block_ends"],
        excluded=f"{d['counts']['after_oddball']:,}",
        kept=f"{d['counts']['A']['retained']:,}",
        odd_a=f"{d['counts']['A']['oddball']:,}",
        each=f"{d['counts']['A']['changepoint']:,}",
        repo="https://github.com/dstekanov/research-lab/blob/main/research/adaptive-learning/experiments/br-002",
    )
    return {"report.html": report, **{k + ".svg": v + "\n" for k, v in plots.items()}}


if __name__ == "__main__":
    for name, content in generate(
        json.loads((HERE / "results.json").read_text())
    ).items():
        (HERE / name).write_text(content, encoding="utf-8")
