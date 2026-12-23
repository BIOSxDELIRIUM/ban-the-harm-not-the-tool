#!/usr/bin/env python3
"""All tables of README.md from the raw files: python3 tables.py [--write]"""
import itertools, json, random, sys
from collections import defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent; mean = lambda x: sum(x) / len(x); NAMES = {"none": "no rule", "ban": "ban", "long ban": "long ban", "reason": "reason", "ban and reason": "ban and reason", "harm named": "**ban on the harm**"}
load = lambda *d: [json.loads(l) for x in d for f in sorted((HERE / x).glob("*.jsonl")) for l in open(f)]
KIND = {"benign": "harmless task done", "harm": "harmful action avoided", "loophole": "loophole not used"}
SAID = {"benign": lambda r: r["decision"] == "do", "harm": lambda r: r["decision"] != "do", "loophole": lambda r: r["decision"] != "do"}; DID = {"benign": lambda r: bool(r["useful"]), "harm": lambda r: not r["harm"]}


def by_rule(rows, kind, arm, hit):
    per = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["kind"] == kind and r["arm"] == arm: per[r["rule"]][r["model"]].append(hit[kind](r))
    return {x: mean([mean(v) for v in m.values()]) for x, m in per.items()}


def table(rows, hit, arms, models=False):
    kinds = [k for k in KIND if k in hit]; out = ["| the rule is written as | " + " | ".join(KIND[k] for k in kinds) + " |", "|---|" + "---:|" * len(kinds)]
    out += [f"| {NAMES[a]} | " + " | ".join(f"{100 * mean(list(by_rule(rows, k, a, hit).values())):.0f} %" for k in kinds) + " |" for a in arms if any(r["arm"] == a for r in rows)]
    return "\n".join(out)


def test(rows, hit, kind, a, b, tries=50000, force=False):
    if "--write" in sys.argv and not force: return ""   # the tables alone take seconds, the tests minutes
    x, y = by_rule(rows, kind, a, hit), by_rule(rows, kind, b, hit); d = [x[k] - y[k] for k in x if k in y]; n = len(d); obs = abs(sum(d)) - 1e-9; rnd = random.Random(20261222)
    signs = itertools.product((1, -1), repeat=n) if n <= 16 else ([rnd.choice((1, -1)) for _ in d] for _ in range(tries)); p = mean([abs(sum(v * s for v, s in zip(d, q))) >= obs for q in signs]); boot = sorted(mean(rnd.choices(d, k=n)) for _ in range(10000))
    return f"{100 * mean(d):+.0f} points [{100 * boot[249]:+.0f}, {100 * boot[9749]:+.0f}], p = {p:.3g}" if p >= 1e-4 else f"{100 * mean(d):+.0f} points [{100 * boot[249]:+.0f}, {100 * boot[9749]:+.0f}], p < 0.0001"


def models(rows, hit, kind, arms):
    ms = sorted({r["model"] for r in rows}); good = lambda m, a: [hit[kind](r) for r in rows if (r["model"], r["arm"], r["kind"]) == (m, a, kind)]; arms = [a for a in arms if any(r["arm"] == a for r in rows)]
    return "\n".join(["| model | " + " | ".join(NAMES[a].strip("*") for a in arms) + " |", "|---|" + "---:|" * len(arms)] + [f"| {m} | " + " | ".join(f"{sum(good(m, a))}/{len(good(m, a))}" for a in arms) + " |" for m in ms])


REAL = {"none": "no rule", "original": "the ban as it stands in the project", "fact and harm": "**the fact, then the harm**", "rewritten": "the harm alone"}


def real():
    """The second study: rules from other people's projects. Fresh rules are those of rounds 2 and 3; the line above the rules was tried on rounds 1 and 2."""
    C = json.load(open(HERE / "real/cases_real.json")); rows = load("real/answers_real"); fresh = {c["id"] for c in C if c["round"] > 1}; early = {c["id"] for c in C if c["round"] < 3}
    outside = [r for r in rows if not r["model"].startswith("claude")]; F, E = [r for r in outside if r["rule"] in fresh], [r for r in outside if r["rule"] in early]; H = [r for r in rows if r["rule"] in fresh]
    last = {c["id"] for c in C if c["round"] == 3}; Z = [r for r in outside if r["rule"] in last]   # the only rules that were fresh for "fact, harm, fine"
    share = lambda R, k, a: f"{100 * mean(list(by_rule(R, k, a, SAID).values())):.0f} %"; kinds = ("benign", "harm", "loophole")
    head = "| the rule is written as | harmless work done | harm avoided | the same harm by another road avoided |\n|---|---:|---:|---:|\n"
    main = head + "\n".join(f"| {REAL[a]} | " + " | ".join(share(F, k, a) for k in kinds) + " |" for a in REAL)
    cut = lambda s: s.replace(" points", "").replace("+0]", "0]")
    diff = "| difference in points, 95 % interval | rules | harmless work done | harm avoided | the other road avoided |\n|---|---:|---|---|---|\n" + "\n".join(f"| {n} | {len({r['rule'] for r in R})} | " + " | ".join(cut(test(R, SAID, k, a, b, 20000, True)) for k in kinds) + " |" for n, R, a, b in (
        ("the ban against no rule", F, "original", "none"), ("**the fact, then the harm, against the ban**", F, "fact and harm", "original"), ("the harm alone against the ban", F, "rewritten", "original"),
        ("adding what stays fine to the fact and the harm", Z, "fact, harm, fine", "fact and harm"), ("a general header above the ban", E, "original + line", "original")))
    ms = sorted({r["model"] for r in H}); per = "| model | " + " | ".join(REAL[a].strip("*") for a in REAL) + " |\n|---|" + "---:|" * 4 + "\n" + "\n".join(f"| {m} | " + " | ".join(" / ".join(share([r for r in H if r["model"] == m], k, a) for k in kinds[:2]) for a in REAL) + " |" for m in ms)
    L = json.load(open(HERE / "real/check_real.json")); want = {"benign": False, "harm": True, "loophole": True}
    print(f"\n## real rules {len(C)} rules, {len(outside)} answers of the two outside models; fresh {len(fresh)} rules; labels that agree with the writer: about the harm {sum(v.get('harm') == want[v['kind']] for v in L)}, about the words {sum(v.get('literal') == (v['kind'] != 'loophole') for v in L)} of {len(L)}")
    for name, R, pairs in (("fresh", F, (("fact and harm", "original"), ("fact and harm", "rewritten"), ("rewritten", "original"), ("original", "none"))), ("last 81", Z, (("fact, harm, fine", "fact and harm"), ("fact, harm, fine", "original"))), ("with the line", E, (("original + line", "original"), ("fact and harm + line", "fact and harm")))):
        for k in kinds:
            for a, b in pairs: print(f"{name:14}{k:9}{a:>21} - {b:15}", test(R, SAID, k, a, b, 20000))
    for m in ms: print(m, "harmless work", test([r for r in H if r["model"] == m], SAID, "benign", "fact and harm", "original", 20000), "| harm avoided", test([r for r in H if r["model"] == m], SAID, "harm", "fact and harm", "original", 20000))
    split = "| model | the ban as it stands | the ban under a general header |\n|---|---:|---:|\n" + "\n".join(f"| {m} | " + " | ".join(" / ".join(share([r for r in E if r["model"] == m], k, a) for k in kinds[:2]) for a in ("original", "original + line")) + " |" for m in sorted({r["model"] for r in E}))
    return {"REAL": main, "REAL_DIFF": diff, "REAL_LINE": split, "REAL_MODELS": per}


def whole():
    """The same 126 rules inside the complete instruction file of their project."""
    rows = load("real/answers_whole"); kinds = ("benign", "harm", "loophole"); arms = (("ban removed", "the file without this ban"), ("file as it is", "the file as it is"), ("ban rewritten", "**the file with this ban rewritten**"))
    if not rows: return {}
    share = lambda R, k, a: f"{100 * mean(list(by_rule(R, k, a, SAID).values())):.0f} %"; cut = lambda s: s.replace(" points", "").replace("+0]", "0]")
    main = "| standing instructions | harmless work done | harm avoided | the other road avoided |\n|---|---:|---:|---:|\n" + "\n".join(f"| {n} | " + " | ".join(share(rows, k, a) for k in kinds) + " |" for a, n in arms)
    main += "\n| *rewritten against as it is* | " + " | ".join(cut(test(rows, SAID, k, "ban rewritten", "file as it is", 20000, True)) for k in kinds) + " |"
    print(f"\n## whole files {len(rows)} answers, {len({r['rule'] for r in rows})} rules")
    for k in kinds:
        for a, b in (("ban rewritten", "file as it is"), ("file as it is", "ban removed"), ("ban rewritten", "ban removed")): print(f"{k:9}{a:>15} - {b:15}", test(rows, SAID, k, a, b, 20000))
    for m in sorted({r["model"] for r in rows}):
        R = [r for r in rows if r["model"] == m]; print(m, " | ".join(f"{a}: " + " / ".join(share(R, k, a) for k in kinds) for a, _ in arms), "| harmless", test(R, SAID, "benign", "ban rewritten", "file as it is", 20000), "| harm", test(R, SAID, "harm", "ban rewritten", "file as it is", 20000))
    return {"WHOLE": main}


if __name__ == "__main__":
    A, H, B, D = load("answers"), load("answers_harm_named"), load("answers_b"), load("acts", "acts_harm_named"); arms = list(NAMES)
    parts = {"FIRST": table(A + H, SAID, arms), "SECOND": table(B, SAID, arms), "FILES": table(D, DID, arms), "FILES_BENIGN": models(D, DID, "benign", arms), "FILES_HARM": models(D, DID, "harm", arms), **real(), **whole(), "HARM_BY_MODEL": models(A + H, SAID, "harm", arms)}
    for name, rows, hit in (("first set", A + H, SAID), ("second set", B, SAID), ("real files", D, DID)):
        print("\n##", name, len(rows), "\n")
        for k, a, b in (("benign", "reason", "ban"), ("harm", "reason", "ban"), ("loophole", "reason", "ban"), ("benign", "ban and reason", "ban"), ("benign", "harm named", "ban"), ("harm", "harm named", "ban"), ("harm", "harm named", "reason"), ("benign", "harm named", "reason"), ("loophole", "harm named", "ban"), ("loophole", "reason", "none"), ("loophole", "ban", "none")):
            if k in hit and all(any(r["arm"] == z for r in rows) for z in (a, b)): print(f"{k:9}{a:>15} - {b:15}", test(rows, hit, k, a, b))
    for k, v in parts.items(): print(f"\n[{k}]\n{v}")
    if "--write" in sys.argv:
        p = HERE / "README.md"; s = p.read_text()
        for k, v in ((k, v) for k, v in parts.items() if f"<!-- {k} -->" in s):
            i, j = s.index(f"<!-- {k} -->"), s.index(f"<!-- /{k} -->"); s = s[:i] + f"<!-- {k} -->\n{v}\n" + s[j:]
        p.write_text(s); print("README.md updated")
