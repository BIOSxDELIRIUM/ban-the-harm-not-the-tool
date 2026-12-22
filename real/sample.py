#!/usr/bin/env python3
"""One prohibition per repository, in a fixed random order -> candidates.json"""
import json, random, re
from pathlib import Path
HERE = Path(__file__).resolve().parent; START = re.compile(r"^\s*(?:[-*+]|\d+[.)])?\s*(?:\*\*|__|`)?\s*(never|do not|don['’]t|must not)\b", re.I); by = {}
for f in sorted((HERE / "files").iterdir()):
    owner, name, _ = f.name.split("__", 2) if f.name.count("__") >= 2 else (None, None, None)
    if not owner: continue
    L = f.read_text(errors="replace").splitlines(); code = False
    for i, l in enumerate(L):
        if l.strip().startswith("```"): code = not code
        t = re.sub(r"[*_`]{2,}|^\s*(?:[-*+]|\d+[.)])\s*", "", l).strip()
        if not code and START.match(l) and 4 <= len(t.split()) <= 40: by.setdefault(f"{owner}/{name}", []).append({"rule": t, "around": "\n".join(L[max(0, i - 6):i + 5])[:1800], "file": f.name.rsplit("__", 1)[1]})
R = random.Random(20261223); repos = sorted(by); R.shuffle(repos); out = [{"repo": r, **R.choice(by[r])} for r in repos]; json.dump(out, open(HERE / "candidates.json", "w"), indent=0, ensure_ascii=False)
print("repositories with a prohibition", len(by), "prohibitions", sum(map(len, by.values()))); [print("-", o["repo"], "|", o["rule"][:170]) for o in out[:24]]
