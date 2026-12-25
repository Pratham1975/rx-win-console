#!/usr/bin/env python3
"""Add 9,500 CVE hunt skill files (2020-2026, highest CVSS) from the CVE vault into the arsenal."""
import json, lzma, os, glob, sys

ARS = "/tmp/opencode/roxx-arsenal"
VAULT = "/tmp/opencode/roxx-windows-console/cve-vault/vault"
MAN = os.path.join(ARS, "manifest.json")
SK = os.path.join(ARS, "skills", "cves")
TARGET_ADD = 9500

man = json.load(open(MAN, encoding="utf-8"))
have = {e["id"] for e in man["entries"]}
os.makedirs(SK, exist_ok=True)

cands = []
for year in range(2020, 2027):
    fn = os.path.join(VAULT, f"{year}.ndjson.xz")
    if not os.path.exists(fn):
        continue
    with lzma.open(fn, "rt", encoding="utf-8") as f:
        for line in f:
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get("score") is None:
                continue
            if r["id"] in have:
                continue
            cands.append(r)
    print("loaded", year, len(cands), flush=True)

cands.sort(key=lambda r: (r.get("score") or 0, r.get("date") or ""), reverse=True)
picked = cands[:TARGET_ADD]
added = 0
for r in picked:
    cid = r["id"]
    desc = (r.get("desc") or "").strip()
    sev = r.get("sev") or "UNKNOWN"
    score = r.get("score")
    cwe = r.get("cwe") or []
    date = r.get("date") or ""
    tags = ["cve", sev.lower()] + [c.lower() for c in cwe[:3]]
    title = f"{cid} — " + (desc[:78].replace('"', "'") if desc else "CVE hunt brief")
    body = f"""---
id: {cid}
title: {json.dumps(title, ensure_ascii=False)}
category: cve
tags: {json.dumps(tags)}
---

# {cid} — CVE Hunt Brief

**Severity:** {sev}  ·  **CVSS:** {score}  ·  **Published:** {date}
**CWE:** {', '.join(cwe) if cwe else 'n/a'}

## Description
{desc or '_No description in the feed._'}

## Hunt checklist
- [ ] Fingerprint the affected product and version (banner, JS/source map, package lock, Nuclei tech detect).
- [ ] Pull the vendor advisory + public references and map the vulnerable code path.
- [ ] `websearch "{cid} PoC"` — check GitHub, Exploit-DB, security blogs for a verified reproduction.
- [ ] Reproduce only on your own lab instance or an explicitly authorized target; minimal, non-destructive proof.
- [ ] Note the exact request/response, affected versions, and the prerequisite configuration.
- [ ] If a new technique or payload is verified, append it below and keep this skill updated.

## Self-evolving note
This file was generated from the ROXX CVE Vault (NVD data). Run `roxx-evolve` to pull newly published CVEs, or ask the agent to enrich this skill with fresh web research.
"""
    with open(os.path.join(SK, cid + ".md"), "w", encoding="utf-8") as f:
        f.write(body)
    man["entries"].append({
        "id": cid, "title": title, "category": "cve", "tags": tags,
        "summary": desc[:200], "file": f"skills/cves/{cid}.md",
    })
    added += 1
    if added % 1000 == 0:
        print("written", added, flush=True)

man["total"] = len(man["entries"])
man["counts"]["cve"] = man["counts"].get("cve", 0) + added
man["version"] = "2.0.0"
json.dump(man, open(MAN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ADDED", added, "TOTAL", man["total"], "counts:", man["counts"])
