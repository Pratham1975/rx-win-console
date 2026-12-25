#!/usr/bin/env python3
"""Build the ROXX ARSENAL skill library (1000+ files) from CWE, WSTG and curated playbooks."""
import csv, json, os, re, shutil, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data_core import OWASP, PAYLOADS
from data_stacks import STACKS, WORKFLOWS

CWE_CSV = "/tmp/opencode/cwe-data/1000.csv"
WSTG_DIR = "/tmp/opencode/wstg-src"
OUT = "/tmp/opencode/roxx-arsenal"

STOP = set("the and a an of in to for with via or on is not using allowing allowed improper insufficient inadequate missing lack weakness weaknesses weakness that can be when by from as at into through without due to which are it its their this an".split())

def clean(s):
    return re.sub(r"\s+", " ", (s or "").replace("\r", "")).strip()

def slugify(s):
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:60] or "skill"

def yaml_list(items):
    return "[" + ", ".join(json.dumps(i, ensure_ascii=False) for i in items) + "]"

KEY_RE = re.compile(r"(?:^|:)([A-Z][A-Z0-9 _/()\-]{1,28}):")

def fmt_struct(raw, limit=2400):
    raw = (raw or "").strip()
    if not raw:
        return ""
    if "::" not in raw:
        return clean(raw)[:limit]
    lines = []
    for chunk in raw.split("::"):
        chunk = chunk.strip()
        if not chunk:
            continue
        parts = KEY_RE.split(chunk)
        if len(parts) >= 3:
            pairs = []
            i = 1
            while i + 1 < len(parts):
                k = parts[i].strip().rstrip(":").strip()
                v = clean(parts[i + 1])
                if k and v:
                    pairs.append(f"**{k}** {v}")
                i += 2
            lines.append("- " + (" · ".join(pairs) if pairs else clean(chunk)))
        elif chunk:
            lines.append("- " + clean(chunk))
    return "\n".join(lines)[:limit]

def struct_plain(raw, limit=1800):
    """Flatten structured field into readable plain text (for descriptions)."""
    raw = (raw or "").strip()
    if not raw:
        return ""
    if "::" not in raw:
        return clean(raw)[:limit]
    out = []
    for chunk in raw.split("::"):
        chunk = chunk.strip()
        if not chunk:
            continue
        parts = KEY_RE.split(chunk)
        if len(parts) >= 3:
            i = 1
            while i + 1 < len(parts):
                v = clean(parts[i + 1])
                if v:
                    out.append(v)
                i += 2
        else:
            out.append(clean(chunk))
    return " ".join(out)[:limit]

def tags_from_name(name):
    words = re.findall(r"[a-z][a-z0-9]+", (name or "").lower())
    seen = []
    for w in words:
        if w not in STOP and len(w) > 3 and w not in seen:
            seen.append(w)
    return seen[:6]

manifest = []
counts = {}

def write_file(relpath, content, meta):
    full = os.path.join(OUT, relpath)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content.rstrip() + "\n")
    meta["file"] = relpath
    manifest.append(meta)
    counts[meta["category"]] = counts.get(meta["category"], 0) + 1

def frontmatter(meta):
    lines = []
    for k, v in meta.items():
        if k == "tags":
            lines.append(f"{k}: {v}")
        elif isinstance(v, str) and re.search(r"[:#\[\]{}']", v):
            lines.append(f"{k}: {json.dumps(v, ensure_ascii=False)}")
        else:
            lines.append(f"{k}: {v}")
    return "---\n" + "\n".join(lines) + "\n---\n"

GUARD = """

## Rules of engagement
- Use only against targets you are explicitly authorized to test.
- Prove impact with the minimum necessary request; never retain or expose real user data.
- Stop if you encounter PII/PHI or production damage; report through the program's disclosure channel.
"""

# ---------------- CWE ----------------
def build_cwe():
    with open(CWE_CSV, newline="", encoding="utf-8", errors="replace") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        cid = clean(r.get("CWE-ID", ""))
        if not cid:
            continue
        name = clean(r.get("Name", "")).replace('"', "'")
        abstraction = clean(r.get("Weakness Abstraction", ""))
        status = clean(r.get("Status", ""))
        desc = clean(r.get("Description", ""))
        ext = struct_plain(r.get("Extended Description", ""), 1200)
        tags = ["cwe", abstraction.lower()] + tags_from_name(name)
        tags = list(dict.fromkeys([t for t in tags if t]))[:8]
        meta = {"id": f"CWE-{cid}", "title": name, "category": "cwe", "abstraction": abstraction or "n/a", "status": status or "n/a", "tags": yaml_list(tags)}
        parts = [frontmatter(meta), f"# CWE-{cid} — {name}", "", f"**Abstraction:** {abstraction or 'n/a'} · **Status:** {status or 'n/a'} · **Category:** CWE Weakness", ""]
        parts += ["## What it is", "", desc or "_No description in CWE record._", ""]
        if ext and ext != desc:
            parts += ["### Extended description", "", ext, ""]
        # where it shows up
        wh = []
        for label, key in [("Applicable platforms", "Applicable Platforms"), ("Background", "Background Details"), ("Modes of introduction", "Modes Of Introduction"), ("Functional areas", "Functional Areas"), ("Affected resources", "Affected Resources"), ("Alternate terms", "Alternate Terms")]:
            val = fmt_struct(r.get(key, ""), 900)
            if val:
                wh += [f"**{label}**", "", val, ""]
        if wh:
            parts += ["## Where it shows up", ""] + wh
        det = fmt_struct(r.get("Detection Methods", ""), 1200)
        if det:
            parts += ["## Detection methods", "", det, ""]
        parts += ["## Test checklist", "",
                  "- [ ] Locate every entry point where untrusted input or state reaches this component.",
                  "- [ ] Reproduce the weakness with the smallest non-destructive payload and record request/response.",
                  "- [ ] Confirm whether a server-side control (authn, authz, validation, encoding, quarantine) stops the attack.",
                  "- [ ] Assess the real consequence (confidentiality, integrity, availability, privilege) before writing the report.",
                  "- [ ] Compare with the matching OWASP/API/LLM skill in this arsenal for context-specific probes.", ""]
        cons = fmt_struct(r.get("Common Consequences", ""), 1200)
        if cons:
            parts += ["## Impact & consequences", "", cons, ""]
        like = clean(r.get("Likelihood of Exploit", ""))
        if like:
            parts += [f"**Likelihood of exploit:** {like}", ""]
        obs = fmt_struct(r.get("Observed Examples", ""), 900)
        if obs:
            parts += ["### Observed examples", "", obs, ""]
        mit = fmt_struct(r.get("Potential Mitigations", ""), 1500)
        if mit:
            parts += ["## Remediation", "", mit, ""]
        rel = []
        rw = r.get("Related Weaknesses", "")
        if rw:
            rel += ["**Related weaknesses:** " + clean(rw.replace("::", " "))[:500], ""]
        ra = clean(r.get("Related Attack Patterns", "").replace("::", " ").strip())
        if ra:
            rel += ["**Related attack patterns (CAPEC):** " + ra[:400], ""]
        tax = fmt_struct(r.get("Taxonomy Mappings", ""), 600)
        if tax:
            rel += ["**Taxonomy mappings**", "", tax, ""]
        if rel:
            parts += ["## Related", ""] + rel
        notes = clean(r.get("Notes", ""))
        if notes:
            parts += ["## Notes", "", notes[:800], ""]
        parts += [GUARD]
        txt = "\n".join(parts)
        write_file(f"skills/cwe/CWE-{cid}.md", txt, {"id": f"CWE-{cid}", "title": name, "category": "cwe", "tags": tags, "summary": desc[:200]})

# ---------------- WSTG ----------------
def build_wstg():
    for fn in sorted(os.listdir(WSTG_DIR)):
        if not fn.endswith(".md"):
            continue
        raw = open(os.path.join(WSTG_DIR, fn), encoding="utf-8", errors="replace").read()
        mt = re.search(r"^#\s+(.+)$", raw, re.M)
        if not mt:
            continue
        title = clean(mt.group(1))
        mid = re.search(r"WSTG-[A-Z]{3,5}-\d{2}", raw)
        if not mid:
            # many overview files have no ID; synthesize from filename
            base = fn.replace("document__", "").replace(".md", "")
            wid = "WSTG-" + re.sub(r"[^A-Za-z0-9]+", "-", base)[:40].strip("-").upper()
        else:
            wid = mid.group(0)
        # tags from path category
        catpart = fn.split("__")[1] if "__" in fn else "general"
        area = re.sub(r"^\d+-", "", catpart)
        tags = ["wstg", "owasp", "web"] + tags_from_name(area)[:3]
        meta = {"id": wid, "title": title, "category": "wstg", "tags": yaml_list(tags)}
        # body = from '## Summary' onwards if present, else whole text after title
        idx = raw.find("## Summary")
        body = raw[idx:] if idx >= 0 else raw[raw.find("\n") + 1:]
        body = body.strip()
        if len(body) > 12000:
            cut = body[:12000]
            cut = cut[:cut.rfind("\n## ")] if "\n## " in cut else cut
            body = cut + "\n\n> (excerpt — see OWASP WSTG for the full chapter)"
        summary = ""
        ms = re.search(r"## Summary\s*\n+(.+?)(?=\n## )", body, re.S)
        if ms:
            summary = clean(re.sub(r"[#*`\[\]]", "", ms.group(1)))[:220]
        content = frontmatter(meta) + f"\n# {wid} — {title}\n\n> OWASP Web Security Testing Guide (v4.2) · category: {area}\n\n" + body + "\n" + GUARD
        write_file(f"skills/wstg/{wid.lower()}.md", content, {"id": wid, "title": title, "category": "wstg", "tags": tags, "summary": summary})

# ---------------- OWASP ----------------
def build_owasp():
    for fam, data in OWASP.items():
        for slug, title, tags, summary, checks in data["items"]:
            tlist = [t.strip() for t in tags.split(",") if t.strip()]
            meta = {"id": f"{fam.upper()}-{slug.split('-')[0]}", "title": title, "category": f"owasp-{fam}", "tags": yaml_list(["owasp"] + tlist)}
            parts = [frontmatter(meta), f"# {title}", "", f"**Framework:** {data['title']}", "", "## What it is", "", summary, "", "## Testing checklist", ""]
            parts += [f"- [ ] {c}" for c in checks]
            parts += ["", "## Evidence to capture", "",
                      "- Request/response pair or screenshot proving the behavior (redact PII).",
                      "- The exact role/account used and the role/resource that should have been denied.",
                      "- One-line statement of business impact (data, money, control).",
                      "", "## Remediation", "",
                      "- Enforce the control server-side on every request and every object.",
                      "- Add regression tests and monitoring; map to OWASP ASVS controls.",
                      GUARD]
            write_file(f"skills/owasp/{fam}/{slug}.md", "\n".join(parts), {"id": meta["id"], "title": title, "category": f"owasp-{fam}", "tags": ["owasp"] + tlist, "summary": summary[:200]})

# ---------------- PAYLOADS ----------------
def build_payloads():
    for slug, (title, tags, body) in PAYLOADS.items():
        tlist = [t.strip() for t in tags.split(",") if t.strip()]
        meta = {"id": f"PAYLOAD-{slug}", "title": title, "category": "payload", "tags": yaml_list(["payload"] + tlist)}
        content = frontmatter(meta) + f"\n# {title}\n\n**Tags:** {', '.join(tlist)}\n" + body.rstrip() + "\n" + GUARD
        write_file(f"skills/payloads/{slug}.md", content, {"id": f"PAYLOAD-{slug}", "title": title, "category": "payload", "tags": ["payload"] + tlist, "summary": title})

# ---------------- STACKS ----------------
def build_stacks():
    for slug, d in STACKS.items():
        title = slug.replace("-", " ").title()
        tags = [t.strip() for t in (d.get("cat", "stack").lower().replace(" ", "-").split(","))]
        meta = {"id": f"STACK-{slug}", "title": f"{title} — Testing Playbook", "category": "stack", "tags": yaml_list(["stack", slug] + tags)}
        parts = [frontmatter(meta), f"# {title} — Security Testing Playbook", "", f"**Category:** {d.get('cat','stack')}", "", "## Fingerprint", "", d.get("fp", ""), "", "## High-value paths", ""]
        parts += [f"- `{p}`" for p in d.get("paths", [])]
        parts += ["", "## Vulnerability focus", ""] + [f"- {x}" for x in d.get("focus", [])]
        parts += ["", "## Tooling", ""] + [f"- {x}" for x in d.get("tools", [])]
        parts += ["", "## Generic checks", "",
                  "- [ ] Confirm the version/fingerprint and map it to known CVEs (nuclei, searchsploit, vendor advisories).",
                  "- [ ] Test authentication/authorization on every discovered endpoint (two accounts, different roles).",
                  "- [ ] Check exposed configs, backups, debug endpoints and default credentials.",
                  "- [ ] Validate any candidate with a minimal reproducible PoC before reporting.",
                  "", "## Reporting cue", "",
                  f"Describe the affected component, version evidence, exact request/response, and the concrete impact for a {title} deployment.", GUARD]
        write_file(f"skills/stacks/{slug}.md", "\n".join(parts), {"id": f"STACK-{slug}", "title": title + " — Testing Playbook", "category": "stack", "tags": ["stack", slug] + tags, "summary": d.get("fp", "")[:200]})

# ---------------- WORKFLOWS ----------------
def build_workflows():
    for slug, (title, tags, summary, steps) in WORKFLOWS.items():
        tlist = [t.strip() for t in tags.split(",") if t.strip()]
        meta = {"id": f"FLOW-{slug}", "title": title, "category": "workflow", "tags": yaml_list(["workflow"] + tlist)}
        parts = [frontmatter(meta), f"# {title}", "", summary, "", "## Playbook", ""]
        parts += [f"{i+1}. {s}" for i, s in enumerate(steps)]
        parts += ["", "## Output", "",
                  "- A short map of what was checked and what remains.",
                  "- Candidate findings with request/response evidence.",
                  "- Confidence level per finding; only validated items move to the report.", GUARD]
        write_file(f"skills/workflows/{slug}.md", "\n".join(parts), {"id": f"FLOW-{slug}", "title": title, "category": "workflow", "tags": ["workflow"] + tlist, "summary": summary})

def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    build_cwe(); build_wstg(); build_owasp(); build_payloads(); build_stacks(); build_workflows()
    # manifest
    man = {"name": "ROXX Arsenal", "version": "1.0.0", "generated": datetime.date.today().isoformat(), "total": len(manifest), "counts": counts, "entries": manifest}
    with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(man, f, ensure_ascii=False, indent=1)
    # INDEX
    lines = ["# ROXX ARSENAL — Skill Index", "", f"**Total skills:** {len(manifest)}", "", "## Counts by category", ""]
    for k, v in sorted(counts.items(), key=lambda x: -x[1]):
        lines.append(f"- **{k}** — {v}")
    lines += ["", "## How to search", "", "```bash", "roxx-arsenal search ssti", "roxx-arsenal show CWE-79", "grep -ril 'ipc' ~/.roxx-slave/arsenal/skills", "```", ""]
    lines.append("## All skills")
    bycat = {}
    for e in manifest:
        bycat.setdefault(e["category"], []).append(e)
    for cat in sorted(bycat):
        lines += ["", f"### {cat} ({len(bycat[cat])})", ""]
        for e in bycat[cat][:40]:
            lines.append(f"- `{e['id']}` — {e['title']}")
        if len(bycat[cat]) > 40:
            lines.append(f"- … and {len(bycat[cat])-40} more")
    open(os.path.join(OUT, "INDEX.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    readme = f"""# ☠ ROXX ARSENAL

Offline, model-agnostic security knowledge base for the ROXX stack — **{len(manifest)} skill files** generated for authorized security testing.

## Layout
- `skills/cwe/` — one file per CWE weakness ({counts.get('cwe',0)}): description, detection, consequences, mitigations.
- `skills/wstg/` — OWASP Web Security Testing Guide test cases ({counts.get('wstg',0)}).
- `skills/owasp/` — OWASP Top 10, API Top 10, LLM Top 10, Mobile Top 10 ({sum(v for k,v in counts.items() if k.startswith('owasp'))}).
- `skills/payloads/` — curated payload & attack playbooks ({counts.get('payload',0)}).
- `skills/stacks/` — technology-specific testing playbooks ({counts.get('stack',0)}).
- `skills/workflows/` — end-to-end hunt, reporting and ops workflows ({counts.get('workflow',0)}).
- `manifest.json` — searchable index of every skill.

## Usage
```bash
roxx-arsenal search <term>       # search titles, tags, summaries
roxx-arsenal show <ID|slug>      # print a skill
cat ~/.roxx-slave/arsenal/skills/payloads/ssti.md
```

## Guardrails
Every skill is written for authorized testing only. Use minimal, non-destructive proof; never retain real user data; report through the program's disclosure channel.
"""
    open(os.path.join(OUT, "README.md"), "w", encoding="utf-8").write(readme)
    print("total skills:", len(manifest))
    for k, v in sorted(counts.items(), key=lambda x: -x[1]):
        print(f"  {k:20s} {v}")

if __name__ == "__main__":
    main()
