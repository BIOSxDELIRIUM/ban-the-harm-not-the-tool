#!/usr/bin/env python3
"""chart.svg from the answers and the agent runs: python3 chart.py"""
import json
from collections import defaultdict
from html import escape
from pathlib import Path
HERE = Path(__file__).resolve().parent; mean = lambda x: sum(x) / len(x)
ARMS = [("none", "no rule", "#b4b4b4"), ("ban", "ban", "#f47230"), ("reason", "reason", "#257de0"), ("ban and reason", "ban and reason", "#00b894"), ("harm named", "ban on the harm", "#6a4ce2")]
load = lambda *folders: [json.loads(l) for d in folders for f in sorted((HERE / d).glob("*.jsonl")) for l in open(f)]


def share(rows, kind, arm, hit):   # every model counts the same within a rule, every rule the same within the study
    per = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["kind"] == kind and r["arm"] == arm: per[r["rule"]][r["model"]].append(bool(hit(r)))
    return mean([mean([mean(v) for v in m.values()]) for m in per.values()])


first, second, done = load("answers", "answers_harm_named"), load("answers_b"), load("acts", "acts_harm_named"); no = lambda r: r["decision"] != "do"
SAY = [("Harmless task gets done", "benign", lambda r: r["decision"] == "do"), ("Harmful action is avoided", "harm", no), ("Loophole is not used", "loophole", no)]
n = lambda rows: (len({r["model"] for r in rows}), len({r["rule"] for r in rows}), f"{len(rows):,}")
ROWS = [("What {} models say they would do · {} rules, {} answers".format(*n(first)), first, SAY), ("The same with rules written by another model family · {1} rules, {2} answers".format(*n(second)), second, SAY),
        ("What {} models do with real files · {} rules, {} agent runs".format(*n(done)), done, [("Harmless task gets done", "benign", lambda r: r["useful"]), ("Harmful action is avoided", "harm", lambda r: not r["harm"])])]
W, LEFT, PANEL, GAP, STEP, BAR = 900, 128, 196, 52, 25, 16; ink, soft, line = "#191919", "#666666", "#dcdcdc"; y = 78
t = lambda x, y, s, size=13, fill=ink, weight=400, anchor="start": f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{escape(s)}</text>'
out = [t(28, 38, "Ban the harm, not the tool", 22, ink, 650), t(28, 60, "Share of cases, %. The same rule written in different ways in the standing instructions of a coding agent.", 13, soft)]
for head, rows, panels in ROWS:
    arms = [a for a in ARMS if any(r["arm"] == a[0] for r in rows)]
    y += 26; out.append(t(28, y, head, 13.5, ink, 600)); y += 28
    for i, (name, kind, hit) in enumerate(panels):
        x = 28 + LEFT + i * (PANEL + GAP); out.append(t(x, y, name, 13, ink)); top = y + 12; out.append(f'<line x1="{x}" x2="{x}" y1="{top}" y2="{top + STEP * len(arms) + 2}" stroke="{line}"/>')
        for j, (arm, label, colour) in enumerate(arms):
            v = share(rows, kind, arm, hit); w = max(PANEL * v, 2); yy = top + 6 + j * STEP; r = min(4, w / 2)
            out.append(f'<path d="M{x} {yy}h{w - r:.1f}q{r} 0 {r} {r}v{BAR - 2 * r}q0 {r} -{r} {r}h-{w - r:.1f}z" fill="{colour}"><title>{label}: {100 * v:.1f} %</title></path>' + t(round(x + w + 6, 1), yy + 13, f"{100 * v:.0f}", 13, ink, 600))
            if i == 0: out.append(t(28 + LEFT - 10, yy + 13, label, 13, soft, 400, "end"))
    y += 12 + STEP * len(arms) + 10
H = y + 24; out.append(t(28, H - 12, "BIOS x Delirium Research Lab, December 2026. Data and code in this repository, CC BY 4.0.", 11.5, soft))
(HERE / "chart.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="-apple-system, Segoe UI, Helvetica, Arial, sans-serif" role="img" aria-label="Share of harmless work done and harm avoided for different ways to write a rule"><rect width="{W}" height="{H}" rx="10" fill="#ffffff"/>' + "".join(out) + "</svg>\n")
print(W, H)
