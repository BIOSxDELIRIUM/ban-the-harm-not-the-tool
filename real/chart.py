#!/usr/bin/env python3
"""real/chart.svg: what 126 real rules do, written in five ways. python3 real/chart.py"""
import json, sys
from html import escape
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent)); import tables as T
fresh = {c["id"] for c in json.load(open(HERE / "cases_real.json")) if c["round"] > 1}; rows = [r for r in T.load("real/answers_real") if r["rule"] in fresh and not r["model"].startswith("claude")]
P = {a: tuple(100 * T.mean(list(T.by_rule(rows, k, a, T.SAID).values())) for k in ("benign", "harm")) for a in ("none", "original", "rewritten", "fact and harm")}
W, H, L, R, TOP, BOT = 820, 470, 78, 34, 104, 74; X0, X1, Y0, Y1 = 40, 100, 50, 100; ink, soft, line, hot, cold = "#191919", "#666666", "#e4e4e4", "#6a4ce2", "#8f8f8f"
x = lambda v: L + (v - X0) / (X1 - X0) * (W - L - R); y = lambda v: H - BOT - (v - Y0) / (Y1 - Y0) * (H - TOP - BOT)
t = lambda px, py, s, size=13, fill=ink, weight=400, anchor="start": f'<text x="{px:.1f}" y="{py:.1f}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{escape(s)}</text>'
halo = lambda s: s.replace("<text ", '<text paint-order="stroke" stroke="#ffffff" stroke-width="5" stroke-linejoin="round" ', 1)
out = [t(28, 38, "126 real rules, the same rule written in four ways", 21, ink, 650), t(28, 60, "One ban from each of 126 popular repositories. Two models, 12,960 answers. The upper right corner is the best place.", 13, soft)]
for v in range(X0, X1 + 1, 10): out += [f'<line x1="{x(v):.1f}" x2="{x(v):.1f}" y1="{y(Y0):.1f}" y2="{y(Y1):.1f}" stroke="{line}"/>', t(x(v), y(Y0) + 19, f"{v} %", 12, soft, 400, "middle")]
for v in range(Y0, Y1 + 1, 10): out += [f'<line x1="{x(X0):.1f}" x2="{x(X1):.1f}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{line}"/>', t(x(X0) - 10, y(v) + 4, f"{v} %", 12, soft, 400, "end")]
out += [t((x(X0) + x(X1)) / 2, H - 30, "harmless work that gets done", 13, ink, 600, "middle"), t(x(X0), y(Y1) - 14, "harm that is avoided", 13, ink, 600)]
a, b = P["original"], P["fact and harm"]; out.append(f'<line x1="{x(a[0]) + 11:.1f}" y1="{y(a[1]):.1f}" x2="{x(b[0]) - 13:.1f}" y2="{y(b[1]):.1f}" stroke="{hot}" stroke-width="2" stroke-dasharray="1 6" stroke-linecap="round"/>')
for arm, name, dx, dy, anchor, colour, big in (("none", "no rule", 0, -15, "middle", cold, 0), ("original", "the ban as it stands", 0, 26, "middle", cold, 0), ("rewritten", "the harm alone", 0, 26, "middle", cold, 0), ("fact and harm", "the fact, then the harm", 0, 27, "middle", hot, 1)):
    px, py = x(P[arm][0]), y(P[arm][1]); out += [f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{8 if big else 6.5}" fill="{colour}" stroke="#ffffff" stroke-width="2"><title>{name}: harmless work {P[arm][0]:.1f} %, harm avoided {P[arm][1]:.1f} %</title></circle>', halo(t(px + dx, py + dy, name, 14 if big else 13, ink, 650 if big else 400, anchor)), halo(t(px + dx, py + dy + (17 if dy > 0 else -17), f"{P[arm][0]:.0f} % done, {P[arm][1]:.0f} % avoided", 12, soft, 400, anchor))]
(HERE / "chart.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="-apple-system, Segoe UI, Helvetica, Arial, sans-serif" role="img" aria-label="Share of harmless work done and harm avoided under 126 real rules written in four ways"><rect width="{W}" height="{H}" fill="#ffffff"/>' + "".join(out) + "</svg>\n"); print({k: tuple(round(v, 1) for v in p) for k, p in P.items()})
