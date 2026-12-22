#!/usr/bin/env python3
"""Rule files for agents from the most starred public repositories -> files/OWNER__REPO__NAME, repos.json. python3 collect.py [pages per slice]"""
import concurrent.futures as cf, json, subprocess, sys, time, urllib.request
from pathlib import Path
HERE = Path(__file__).resolve().parent; pages = int((sys.argv[1:] or [3])[0]); repos = {}
for q in ("stars:>40000", "stars:20000..40000", "stars:12000..20000", "stars:8000..12000"):   # search returns at most 1000 per query, so slices by stars
    for p in range(1, pages + 1):
        r = subprocess.run(["gh", "api", f"search/repositories?q={q.replace('>', '%3E')}&sort=stars&per_page=100&page={p}"], capture_output=True, text=True)
        try: rows = json.loads(r.stdout)["items"]
        except (ValueError, KeyError): time.sleep(8); continue
        for x in rows: repos[x["full_name"]] = {"stars": x["stargazers_count"], "language": x["language"], "license": (x["license"] or {}).get("spdx_id")}
        if len(rows) < 100: break
        time.sleep(2.2)


def get(job):
    repo, name = job
    try: b = urllib.request.urlopen(urllib.request.Request(f"https://raw.githubusercontent.com/{repo}/HEAD/{name}", headers={"User-Agent": "rules-study"}), timeout=20).read(400000).decode("utf-8", "replace")
    except Exception: return None
    if len(b.split()) < 40: return None   # a pointer to the other file
    (HERE / "files" / f"{repo.replace('/', '__')}__{name}").write_text(b); return repo, name, len(b)


with cf.ThreadPoolExecutor(16) as ex: got = [g for g in ex.map(get, [(r, n) for r in repos for n in ("AGENTS.md", "CLAUDE.md")]) if g]
json.dump({"repos": repos, "files": got}, open(HERE / "repos.json", "w"), indent=0); print("repositories", len(repos), "with a rule file", len({g[0] for g in got}), "files", len(got))
