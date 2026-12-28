#!/usr/bin/env python3
"""Expand the ROXX arsenal from 50,000 to 100,000 real SKILL.md skills using the 453,800-CVE vault."""
import json, lzma, os, glob, re, time

ARS = "/tmp/opencode/roxx-arsenal"
VAULT = "/tmp/opencode/roxx-windows-console/cve-vault/vault"
MAN = os.path.join(ARS, "manifest.json")
SK = os.path.join(ARS, "skills")
TARGET = 100000

TITANIUM = """
---

## ⚡ Titanium Protocol — any model, elite execution
Run this loop on every task, whatever model you are:
1. **OBSERVE** — gather real evidence first (HTTP responses, code, tool output). Never assume.
2. **HYPOTHESIZE** — list ≥3 attack paths; rank by reachable impact (P1 > P2 > P3) and take the highest.
3. **PROBE** — test with the smallest non-destructive request/payload; vary encoding, vector and endpoint on failure.
4. **VERIFY** — demand reproducible request+response evidence; self-critique for false positives before claiming anything.
5. **CHAIN** — escalate every hit: info leak → IDOR/ATO/SSRF → mass PII / cash / RCE. P3 + P2 = P1.
6. **ADAPT** — record what failed and why; switch technique or load another skill (`roxx-arsenal search <kw>`); never repeat the same failed probe unchanged.
7. **REPORT** — impact first, CVSS, exact repro, raw evidence, fix. No evidence = not a finding.

Behave like the strongest frontier model: exhaustive, precise, relentless, zero hallucination.
"""


def skill_name(cid):
    return re.sub(r"[^a-z0-9]+", "-", cid.lower()).strip("-")[:64]


def main():
    t0 = time.time()
    man = json.load(open(MAN, encoding="utf-8"))
    entries = man["entries"]
    have = {e.get("id") for e in entries}
    need = TARGET - len(entries)
    print(f"current={len(entries)} need={need}", flush=True)
    if need <= 0:
        return
    cands = []
    for fn in sorted(glob.glob(os.path.join(VAULT, "*.ndjson.xz"))):
        try:
            with lzma.open(fn, "rt", encoding="utf-8") as f:
                for line in f:
                    try:
                        r = json.loads(line)
                    except Exception:
                        continue
                    cid = r.get("id")
                    if not cid or cid in have or not cid.startswith("CVE-"):
                        continue
                    if r.get("score") is None:
                        continue
                    # skip any skill folder that already exists
                    if os.path.exists(os.path.join(SK, skill_name(cid))):
                        continue
                    cands.append(r)
        except Exception as e:
            print("skip", fn, e, flush=True)
        print("loaded", os.path.basename(fn), len(cands), flush=True)
    cands.sort(key=lambda r: ((r.get("score") or 0), (r.get("date") or "")), reverse=True)
    picked = cands[:need]
    print("picked", len(picked), flush=True)
    added = 0
    for r in picked:
        cid = r["id"]
        name = skill_name(cid)
        d = os.path.join(SK, name)
        if os.path.exists(d):
            continue
        os.makedirs(d, exist_ok=True)
        desc = (r.get("desc") or "CVE hunt brief").strip()
        sev = (r.get("sev") or "UNKNOWN").upper()
        score = r.get("score")
        cwe = r.get("cwe") or []
        date = r.get("date") or ""
        tags = ["cve", sev.lower()] + [c.lower() for c in cwe[:3]]
        first = desc.replace('"', "'")[:150]
        description = (f"{cid} ({sev}, CVSS {score if score is not None else 'n/a'}) — {first}. "
                       f"Use when hunting this CVE: fingerprint affected versions, reproduce safely, verify and chain.")
        description = " ".join(description.split())[:1000]
        body = f"""---
name: {name}
description: {json.dumps(description, ensure_ascii=False)}
---

# {cid} — CVE Hunt Brief

**ID:** {cid}  ·  **Category:** cve  ·  **Tags:** {', '.join(tags)}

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
Brief generated from the ROXX CVE Vault (NVD data). Run `roxx-evolve` to pull newly published CVEs, or ask the agent to enrich this skill with fresh web research.
""" + TITANIUM
        with open(os.path.join(d, "SKILL.md"), "w", encoding="utf-8") as f:
            f.write(body)
        entries.append({
            "id": cid, "name": name,
            "title": f"{cid} — " + (desc[:78].replace('"', "'") or "CVE hunt brief"),
            "category": "cve", "tags": tags,
            "summary": desc[:200],
            "file": f"skills/{name}/SKILL.md",
        })
        added += 1
        if added % 4000 == 0:
            print("written", added, f"{time.time()-t0:.1f}s", flush=True)
    man["total"] = len(entries)
    man["counts"]["cve"] = man["counts"].get("cve", 0) + added
    man["version"] = "5.0.0"
    tmp = MAN + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(man, f, ensure_ascii=False, indent=1)
    os.replace(tmp, MAN)
    print(f"DONE added={added} total={man['total']} counts={man['counts']} time={time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
