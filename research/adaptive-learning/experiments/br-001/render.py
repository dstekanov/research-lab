"""Create inline and standalone SVG interval plots and an offline HTML report."""

import json
from pathlib import Path
from string import Template

HERE = Path(__file__).resolve().parent
LABELS = {
    "error": "Prediction error",
    "context": "Context",
    "uncertainty": "Uncertainty",
    "surprise": "Surprise",
    "interaction": "Surprise × context",
    "hit": "Hit",
    "changepoint": "Changepoint",
    "oddball": "Oddball",
}
COLORS = {"interaction": "#105e50", "changepoint": "#b64517", "oddball": "#205c9c"}
PUBLISHED_P = [
    "6 × 10⁻¹⁷",
    "0.003",
    "4 × 10⁻⁹",
    "0.43",
    "4 × 10⁻¹²",
    "0.001",
    "2 × 10e-9",
    "8 × 10e-8",
]


def plot(data, keys, low, high, ticks, title):
    height = 67 + len(keys) * 49

    def x(v):
        return 207 + (v - low) * 435 / (high - low)

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{height}" viewBox="0 0 760 {height}" role="img" aria-label="{title}"><title>{title}</title>',
        f'<rect width="760" height="{height}" fill="#fff"/>',
        '<g font-family="Arial,sans-serif" fill="#17322f" font-size="17">',
        '<g fill="#546962" font-size="13" font-weight="bold"><text x="14" y="21">MODERATOR</text><text x="205" y="21">MEAN AND 95% CI</text><text x="740" y="21" text-anchor="end">MEAN</text></g>',
    ]
    for tick in ticks:
        px = x(tick)
        line = "#52665e" if tick == 0 else "#dbe5e1"
        lines.append(
            f'<path d="M{px:.2f} 31 V{height - 31}" stroke="{line}" stroke-width="1.3"/><text x="{px:.2f}" y="{height - 9}" font-size="15" fill="#4c655d" text-anchor="middle">{tick:g}</text>'
        )
    for i, key in enumerate(keys):
        d = data[key]
        a, b = map(x, d["ci95"])
        m = x(d["mean"])
        color = COLORS.get(key, "#385c60")
        y = 56 + 49 * i
        lines.append(
            f'<g fill="{color}" font-weight="bold"><title>{LABELS[key]} {d["mean"]:.5f} [{d["ci95"][0]:.5f}, {d["ci95"][1]:.5f}]</title><text x="14" y="{y + 6}">{LABELS[key]}</text><path d="M{a:.2f} {y} H{b:.2f} M{a:.2f} {y - 6} v12 M{b:.2f} {y - 6} v12" stroke="{color}" stroke-width="3"/><circle cx="{m:.2f}" cy="{y}" r="7" stroke="white" stroke-width="1.5"/><text x="740" y="{y + 6}" text-anchor="end">{d["mean"]:+.4f}</text></g>'
        )
    return "\n".join(lines + ["</g></svg>"])


def build():
    result = json.loads((HERE / "results.json").read_text())
    audit = json.loads((HERE / "audit.json").read_text())["primary"]
    data = result["estimates"]
    charts = {
        "contexts": plot(
            data,
            list(LABELS)[6:],
            -0.5,
            0.5,
            [-0.5, -0.25, 0, 0.25, 0.5],
            "Surprise effects by context, Figure 2 supplement 1",
        ),
        "coefficients": plot(
            data,
            list(LABELS)[:6],
            -0.2,
            1,
            [-0.2, 0, 0.2, 0.4, 0.6, 0.8, 1],
            "Figure 2F coefficients excluding the intercept",
        ),
    }
    for name, svg in charts.items():
        (HERE / (name + ".svg")).write_text(svg + "\n")
    rows = []
    for (key, label), pubp in zip(LABELS.items(), PUBLISHED_P):
        est = data[key]
        ref = result["comparison"][key]
        passed = all(row["within"] for row in ref.values())
        missed = ", ".join(
            {"mean": "mean", "sem": "SEM", "t": "t"}[k]
            for k, v in ref.items()
            if not v["within"]
        )
        status = (
            '<span class="ok">Pass</span>'
            if passed
            else f'<span class="miss">{missed}</span>'
        )
        pub = (
            f"{ref['mean']['published']:.2f} ± {ref['sem']['published']:.2f}"
            if "mean" in ref
            else "—"
        )
        rows.append(
            f"""<tr><th scope="row">{label}</th><td>{pub}</td><td>{est["mean"]:.4f} ± {est["sem"]:.4f}</td><td>{ref["t"]["published"]:.1f}</td><td>{est["t"]:.4f}</td><td>{pubp}</td><td>{est["p"]:.4g}</td><td>{status}</td></tr>"""
        )
    html = Template((HERE / "template.html.in").read_text()).substitute(
        **charts,
        rows="\n".join(rows),
        audit_t=f"{audit['t']:.8f}",
        primary_t=f"{data['interaction']['t']:.8f}",
    )
    (HERE / "report.html").write_text(html)


if __name__ == "__main__":
    build()
