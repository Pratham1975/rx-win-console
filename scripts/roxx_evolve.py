#!/usr/bin/env python3
"""
roxx-evolve — self-expanding CVE learner for the ROXX Arsenal.

Pulls the newest exploited / critical CVEs from CISA KEV + NVD, creates new
`skills/cves/<CVE>.md` hunt briefs, and updates manifest.json. Designed to be
run on a schedule (cron / automation) or on demand:

    roxx-evolve            pull CISA KEV + NVD recent, add new CVE skills
    roxx-evolve --check    show whether new CVEs are available (no write)
    roxx-evolve --stats    arsenal stats

Self-healing: if the arsenal is missing, it recreates the folder + manifest.
"""
import json, os, sys, datetime, urllib.request

ARS = os.environ.get("ROXX_ARSENAL_DIR") or os.path.join(os.path.expanduser("~"), ".roxx-slave", "arsenal")
SK = os.path.join(ARS, "skills", "cves")
MAN = os.path.join(ARS, "manifest.json")
UA = {"User-Agent": "roxx-evolve/2.0 (+https://github.com/mihirshishulkar-SCOPEX/roxx-windows-console)"}


def get(url, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    return urllib.request.urlopen(req, timeout=timeout).read()


def load_man():
    if not os.path.exists(MAN):
        os.makedirs(ARS, exist_ok=True)
        return {"name": "ROXX Arsenal", "version": "2.0.0", "total": 0, "counts": {}, "entries": []}
    try:
        return json.load(open(MAN, encoding="utf-8"))
    except Exception:
        return {"name": "ROXX Arsenal", "version": "2.0.0", "total": 0, "counts": {}, "entries": []}


def save_man(man):
    os.makedirs(ARS, exist_ok=True)
    tmp = MAN + ".tmp"
    json.dump(man, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, MAN)


def fetch_kev():
    d = json.loads(get("https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json", 40))
    out = []
    for v in d.get("vulnerabilities", [])[-120:]:
        desc = f"{v.get('vendorProject','')} {v.get('product','')} — {v.get('shortDescription','')}"
        out.append({"id": v.get("cveID"), "sev": "KEV", "score": None, "cwe": [],
                    "date": v.get("dateAdded", ""), "desc": desc[:900]})
    return out


def fetch_nvd_recent(days=5):
    end = datetime.datetime.utcnow()
    start = end - datetime.timedelta(days=days)
    url = ("https://services.nvd.nist.gov/rest/json/cves/2.0?pubStartDate="
           + start.strftime("%Y-%m-%dT%H:%M:%S.000") + "&pubEndDate=" + end.strftime("%Y-%m-%dT%H:%M:%S.000"))
    d = json.loads(get(url, 60))
    out = []
    for it in d.get("vulnerabilities", [])[:150]:
        c = it.get("cve", {})
        cid = c.get("id", "")
        if not cid.startswith("CVE-"):
            continue
        desc = next((x.get("value", "") for x in c.get("descriptions", []) if x.get("lang") == "en"), "")
        m = c.get("metrics", {}) or {}
        score = None; sev = None
        for key in ("cvssMetricV31", "cvssMetricV40", "cvssMetricV30", "cvssMetricV2"):
            if m.get(key):
                cd = m[key][0].get("cvssData", {}) or {}
                score = cd.get("baseScore")
                sev = m[key][0].get("baseSeverity") or cd.get("baseSeverity")
                break
        cwe = []
        for w in c.get("weaknesses", []) or []:
            for x in w.get("description", []) or []:
                v = (x.get("value") or "").upper()
                if v.startswith("CWE-") and v not in cwe:
                    cwe.append(v)
        out.append({"id": cid, "sev": (sev or "UNKNOWN").upper(), "score": score, "cwe": cwe[:4],
                    "date": (c.get("published") or "")[:10], "desc": desc[:900]})
    return out


def add_records(records, check=False):
    man = load_man()
    have = {e.get("id") for e in man.get("entries", [])}
    new = [r for r in records if r.get("id") and r["id"] not in have]
    if check:
        return len(new), len(have)
    if not new:
        return 0, len(have)
    os.makedirs(SK, exist_ok=True)
    for r in new:
        cid = r["id"]; desc = (r.get("desc") or "").strip(); sev = r.get("sev") or "UNKNOWN"
        cwe = r.get("cwe") or []; date = r.get("date") or ""
        tags = ["cve", sev.lower()] + [c.lower() for c in cwe[:3]]
        title = f"{cid} — " + (desc[:78].replace('"', "'") if desc else "CVE hunt brief")
        body = f"""---
id: {cid}
title: {json.dumps(title, ensure_ascii=False)}
category: cve
tags: {json.dumps(tags)}
---

# {cid} — CVE Hunt Brief

**Severity:** {sev}  ·  **CVSS:** {r.get('score')}  ·  **Published:** {date}
**CWE:** {', '.join(cwe) if cwe else 'n/a'}

## Description
{desc or '_No description in the feed._'}

## Hunt checklist
- [ ] Fingerprint the affected product and version (banner, JS/source map, package lock, Nuclei tech detect).
- [ ] Pull the vendor advisory + public references and map the vulnerable code path.
- [ ] `websearch "{cid} PoC"` — check GitHub, Exploit-DB, security blogs for a verified reproduction.
- [ ] Reproduce only on your own lab instance or an explicitly authorized target; minimal, non-destructive proof.
- [ ] Note the exact request/response, affected versions, and prerequisite configuration.
- [ ] If a new technique or payload is verified, append it below and keep this skill updated.

## Self-evolving note
Generated by roxx-evolve from CISA KEV / NVD. Enrich it with fresh web research when hunting.
"""
        open(os.path.join(SK, cid + ".md"), "w", encoding="utf-8").write(body)
        man["entries"].append({"id": cid, "title": title, "category": "cve", "tags": tags,
                               "summary": desc[:200], "file": f"skills/cves/{cid}.md"})
    man["total"] = len(man["entries"])
    man["counts"]["cve"] = man["counts"].get("cve", 0) + len(new)
    save_man(man)
    return len(new), len(man["entries"])


def main():
    args = sys.argv[1:]
    if args and args[0] == "--stats":
        man = load_man()
        print(f"ROXX ARSENAL — {man.get('total', 0):,} skills")
        for k, v in sorted((man.get("counts") or {}).items(), key=lambda x: -x[1]):
            print(f"  {k:22s} {v:,}")
        return
    records = []
    errs = []
    try:
        records += fetch_kev()
    except Exception as e:
        errs.append(f"KEV: {e}")
    for days in (5, 21, 90):
        try:
            records += fetch_nvd_recent(days)
            break
        except Exception as e:
            errs.append(f"NVD({days}d): {e}")
    if not records:
        print("[roxx-evolve] no intel fetched:", "; ".join(errs))
        sys.exit(1)
    if args and args[0] == "--check":
        new, total = add_records(records, check=True)
        print(f"[roxx-evolve] {len(records)} intel records fetched · {new} new CVEs not yet in arsenal · {total:,} current skills")
        return
    added, total = add_records(records)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        log = os.path.join(os.path.dirname(ARS), "evolve.log")
        with open(log, "a", encoding="utf-8") as f:
            f.write(f"{stamp} fetched={len(records)} added={added} total={total} errs={'; '.join(errs)}\n")
    except Exception:
        pass
    print(f"[roxx-evolve] fetched {len(records)} intel records · added {added} new CVE skills · total {total:,}")


if __name__ == "__main__":
    main()
