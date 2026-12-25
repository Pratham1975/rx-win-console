#!/usr/bin/env bash
# roxx-arsenal — search the ROXX ARSENAL skill library (1264+ skills, offline).
# Usage: roxx-arsenal search <terms...> | show <ID|slug> | list <category> | stats | random
set -euo pipefail
AR="${ROXX_ARSENAL_DIR:-$HOME/.roxx-slave/arsenal}"
exec python3 - "$AR" "$@" <<'PY'
import json, os, sys, random
base = sys.argv[1]; args = sys.argv[2:]
man = json.load(open(os.path.join(base, "manifest.json"), encoding="utf-8"))
entries = man["entries"]
cmd = args[0] if args else "help"
def out(e, full=False):
    print(f"[{e['category']}] {e['id']} — {e['title']}")
    print(f"  file: {os.path.join(base, e['file'])}")
    print(f"  tags: {', '.join(e.get('tags', []))}")
    s = e.get('summary') or ''
    if s: print(f"  {s[:240]}")
    if full:
        print("\n" + open(os.path.join(base, e['file']), encoding='utf-8').read())
if cmd == "search":
    q = " ".join(args[1:]).lower().split()
    if not q: print("usage: roxx-arsenal search <terms>"); sys.exit(1)
    hits = []
    for e in entries:
        hay = (e["id"] + " " + e["title"] + " " + e.get("summary","") + " " + " ".join(e.get("tags", []))).lower()
        if all(t in hay for t in q): hits.append(e)
    print(f"{len(hits)} match(es) for: {' '.join(q)}\n")
    for e in hits[:60]: out(e)
    if len(hits) > 60: print(f"... and {len(hits)-60} more")
elif cmd in ("show", "cat"):
    if len(args) < 2: print("usage: roxx-arsenal show <ID|slug>"); sys.exit(1)
    q = args[1].lower()
    hit = next((e for e in entries if e["id"].lower() == q or e["id"].lower() == q.replace("_","-") or q in e["id"].lower() or q in e["title"].lower()), None)
    if not hit: print("no skill matched", q); sys.exit(1)
    out(hit, full=True)
elif cmd == "list":
    cat = args[1].lower() if len(args) > 1 else ""
    for e in entries:
        if not cat or e["category"].lower().startswith(cat): print(f"{e['id']:22s} {e['title']}")
elif cmd == "stats":
    print(f"ROXX ARSENAL — {man['total']} skills (v{man['version']}) at {base}")
    for k, v in sorted(man["counts"].items(), key=lambda x: -x[1]): print(f"  {k:22s} {v}")
elif cmd == "random":
    e = random.choice(entries); out(e, full=True)
else:
    print(__doc__ if False else "commands: search <terms> | show <ID|slug> | list <category> | stats | random")
PY
