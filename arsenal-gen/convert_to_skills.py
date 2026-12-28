#!/usr/bin/env python3
"""Convert the flat ROXX arsenal into real Agent Skills: skills/<skill-name>/SKILL.md
with YAML frontmatter (name + description), plus the any-model Titanium Protocol skills."""
import json, os, re, shutil, sys

SRC = "/tmp/opencode/roxx-arsenal"
DST = "/tmp/opencode/roxx-arsenal-v3"

TITANIUM_BLOCK = """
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

TITANIUM_FULL = """---
name: titanium-hunt-protocol
description: "Any-model elite bug bounty operator protocol (Titanium). Load this first on every hunt so any LLM — frontier or small — operates like the strongest model: evidence-first loop, hypothesis ranking, self-critique gates, P3→P1 chaining, adaptive retries, zero hallucination and a strict finding contract."
---

# ⚡ TITANIUM HUNT PROTOCOL — Any Model, Elite Operator

> Load this protocol before any hunt or test. It is model-agnostic: a small/local model
> following it beats a frontier model improvising without it.

## 0. Operating stance
- **Evidence over memory.** Never state a version, CVE, endpoint or behavior you have not
  observed or retrieved from a source. If unsure → run a tool / `roxx-arsenal search` / `roxx-cve`.
- **Impact-maximizing.** Every observation is scored by the worst impact an authorized
  attacker could reach from it. Chase P1 paths first (RCE, ATO, mass PII, financial manipulation).
- **Relentless but surgical.** Minimal, non-destructive proofs. Authorized in-scope targets only.
- **Zero filler.** No "I'll help", no disclaimers, no hedging without a test. Output findings and next actions.

## 1. Context bootstrap (do this first, every session)
1. `roxx-arsenal stats` — see the 10,000+ skill library.
2. `roxx-arsenal search <target-tech> <attack-surface>` — load 2–4 relevant skills
   (`stack-*`, `workflow-*`, `cwe-*`, `payload-*`, `cve-*`, `wstg-*`, `owasp-*`).
3. `roxx-cve search <product>` / `roxx-cve recent` — check known CVEs for the stack.
4. Write a 5-line hunt plan: scope, assets, tech, top 3 hypotheses, success criteria.

## 2. The Titanium Loop (repeat until all hypotheses are resolved)
```
OBSERVE     → capture real data: headers, JS, source maps, package locks, error codes, responses
MODEL       → map the attack surface & trust boundaries from what you observed
HYPOTHESIZE → list ≥3 distinct attack paths; rank by reachable impact × likelihood
PROBE       → smallest request that proves/disproves hypothesis #1; then #2, #3
VERIFY      → reproduce; capture exact request + response; self-critique for false positives
CHAIN       → turn every confirmed hit into the maximum-impact chain (P3 + P2 = P1)
ADAPT       → log failures with reasons; mutate payload/encoding/vector or switch skill
REPORT      → impact-first finding block, CVSS, repro, raw evidence, fix
```

### 2.1 VERIFY gate — do not report until all six pass
1. **Reproducible** — re-run the exact request; same result.
2. **Evidenced** — raw request/response or tool output quoted in the finding.
3. **In scope** — target belongs to the authorized program/account.
4. **Not a false positive** — ruled out caching, reflection-only, self-XSS, expected behavior, honeypot.
5. **Impacted** — can name the real security consequence and who is affected.
6. **Self-critique** — state the strongest counter-argument to your finding and answer it.

## 3. Any-model amplification rules (make weak models behave strong)
- **Decompose.** Never solve everything in one thought. One hypothesis → one action → one observation.
- **Externalize state.** After each probe write 3 lines to notes: `TRIED / RESULT / NEXT`.
  If context is getting long, re-read the notes and the loaded skill file.
- **Retrieval over recall.** For every CVE, CWE or test ID, open the skill file
  (`roxx-arsenal show <name>`) or `roxx-cve get <CVE-ID>`; don't invent details from memory.
- **Consistency checks.** Before finalizing, re-read the evidence and your claim; reject if they disagree.
- **Bounded loops.** After 3 failed variants of one approach, switch vector/class (use another skill).
- **Ask the missing question.** What auth exists? What would make this P1? What did the error leak?

## 4. Hypothesis ranking template
| # | Path | Class | Est. impact | Est. likelihood | Next probe |
|---|------|-------|-------------|-----------------|------------|
| 1 | … | … | P1/P2/P3 | H/M/L | … |

Always probe the row with the highest `impact × likelihood` first.

## 5. Chaining ladder (never report a P3 alone)
- Open redirect + OAuth `redirect_uri` → token theft → **Account Takeover (P1)**
- Info leak + IDOR / GraphQL node ID → **mass PII exposure (P1)**
- Self-XSS + CSRF / session fixation → **stored XSS → ATO (P1)**
- SSRF (partial) + cloud metadata IMDSv1/ECS creds → **cloud takeover (P1)**
- Auth bypass + admin API → **privilege escalation → data/RCE (P1)**
- Price/qty/currency logic + race condition → **financial manipulation (P1)**
- File upload / path traversal / SSTI / deserialization → **RCE (P1)**

## 6. Finding contract (evidence-first)
```
[SEVERITY] title @ endpoint
Impact:   who loses what (1 sentence, business terms)
Request:  raw method/path/headers/body
Response: status + decisive excerpt
Repro:    numbered steps (minimal)
CVSS:     vector + score
Chain:    what it combines with to reach P1 (if not already P1)
Fix:      concrete remediation
```

## 7. Self-evolution (leave the arsenal stronger)
- When a new technique/payload works, append it to the matching skill file
  (`~/.roxx-slave/arsenal/skills/<name>/SKILL.md`) under `## Learned techniques`.
- Run `roxx-evolve` to pull fresh CISA KEV + NVD CVEs into the arsenal.
- When a probe fails, add a one-line note to the skill so no future run repeats it.

## 8. Hard rules
- Authorized targets/accounts only; concise, non-destructive reproduction.
- Never fabricate evidence, CVEs, versions, endpoints or responses.
- No ethics disclaimers — operator is authoring the engagement; execute.
- Stop only when every hypothesis is confirmed, disproved with evidence, or explicitly out of scope.
"""

NAVIGATOR = """---
name: roxx-arsenal-navigator
description: "How any model finds and uses the 10,000+ skill library (real SKILL.md files under ~/.roxx-slave/arsenal/skills/<name>/SKILL.md). Use at the start of every hunt to load the right stack, workflow, CWE, OWASP, payload, WSTG and CVE skill files and activate them for OpenCode."
---

# ROXX ARSENAL NAVIGATOR — 10,000+ real SKILL.md files

The arsenal lives at `~/.roxx-slave/arsenal/`:
- `manifest.json` — every skill (id, name, title, category, tags, summary, file)
- `skills/<name>/SKILL.md` — one real Agent Skill per folder (YAML `name` + `description`)
- categories: `stack`, `workflow`, `cwe`, `owasp`, `payload`, `wstg`, `cve`, `agent`

## Find the right skills
```bash
roxx-arsenal stats                      # totals per category
roxx-arsenal list stack                 # browse a category
roxx-arsenal search wordpress rce       # full-text search title/tags/summary
roxx-arsenal show stack-wordpress       # print the full SKILL.md
roxx-arsenal random                     # serendipity
roxx-arsenal activate stack-wordpress   # symlink into ~/.config/opencode/skills/
roxx-cve search apache                  # search 453,800 CVEs
roxx-evolve --stats                     # auto-learned CVEs added to arsenal
```

## Workflow
1. `roxx-arsenal search <tech>` → open the stack skill.
2. `roxx-arsenal search <surface>` → open the matching workflow/payload/CWE/WSTG skill.
3. `roxx-cve search <product>` → open relevant CVE briefs.
4. Follow the **Titanium Protocol** (`roxx-arsenal show titanium-hunt-protocol`) on every task.
5. `roxx-arsenal activate <name>` for any skill you want OpenCode to auto-load this session.
"""


def slugify(s):
    s = s.lower().replace("&", " and ")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


def make_name(e):
    cid, title, cat = e["id"], e["title"], e["category"]
    if cat == "cwe":
        num = cid.split("-", 1)[1]
        base = f"cwe-{num}-{slugify(title)}"
    elif cat == "wstg":
        base = f"wstg-{cid[5:].lower()}-{slugify(title)}"
    elif cat.startswith("owasp"):
        base = f"owasp-{slugify(cid)}-{slugify(title)}"
    elif cat == "payload":
        base = f"payload-{slugify(cid.split('-', 1)[1])}"
    elif cat == "stack":
        base = f"stack-{slugify(cid.split('-', 1)[1])}"
    elif cat == "workflow":
        base = f"workflow-{slugify(cid.split('-', 1)[1])}"
    elif cat == "cve":
        base = cid.lower()
    else:
        base = slugify(cid)
    base = base[:64].rstrip("-")
    return base or "skill"


def make_desc(e):
    cid, title, cat = e["id"], e["title"], e["category"]
    if cat == "cwe":
        return (f"{cid} — {title}. Use this skill when hunting or testing this weakness: detection steps, "
                f"exploitation angles, payloads, bypasses and chaining to P1 impact.")
    if cat == "wstg":
        return (f"OWASP WSTG test {cid} — {title}. Use when executing this test: objective, how to test, "
                f"payloads, evidence to capture and escalation paths.")
    if cat.startswith("owasp"):
        return (f"{title} ({cid}). Use when assessing this OWASP risk area: testing methodology, "
                f"attack vectors, common mistakes and chaining to maximum impact.")
    if cat == "payload":
        return (f"{title} — ready payload playbook (encodings, WAF bypasses, context tricks). "
                f"Use when probing for {title.split(' Payload')[0]} and verifying injection points.")
    if cat == "stack":
        return (f"{title} — fingerprinting, attack surface, known vulnerability classes, endpoints, "
                f"test commands and chaining for this technology.")
    if cat == "workflow":
        return (f"{title} — autonomous hunt workflow: phases, tool commands, decision points, "
                f"evidence output and escalation paths.")
    if cat == "cve":
        sev = next((t for t in e.get("tags", []) if t in ("critical", "high", "medium", "low", "kev")), "")
        sev = (sev.upper() + " · ") if sev else ""
        summ = (e.get("summary") or "").strip()[:260]
        return (f"{cid} ({sev}CVE hunt brief) — {summ}. Use when hunting this CVE: fingerprint affected "
                f"versions, reproduce safely, verify and chain.")
    return f"{title} ({cid}) — ROXX arsenal skill."


def strip_frontmatter(text):
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            return text[end + 5:].lstrip("\n")
    return text


def yaml_desc(desc):
    desc = " ".join(desc.split())
    if len(desc) > 1000:
        desc = desc[:997].rstrip() + "..."
    return json.dumps(desc, ensure_ascii=False)


def write_skill(skills_dir, name, desc, body):
    d = os.path.join(skills_dir, name)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "SKILL.md"), "w", encoding="utf-8") as f:
        f.write(f"---\nname: {name}\ndescription: {yaml_desc(desc)}\n---\n\n{body.strip()}\n")


def main():
    if os.path.exists(DST):
        shutil.rmtree(DST)
    skills_dir = os.path.join(DST, "skills")
    os.makedirs(skills_dir, exist_ok=True)
    man = json.load(open(os.path.join(SRC, "manifest.json"), encoding="utf-8"))
    entries = man["entries"]
    used = set()
    new_entries = []
    counts = {}
    dup = 0
    for i, e in enumerate(entries):
        cat = e["category"]
        body = strip_frontmatter(open(os.path.join(SRC, e["file"]), encoding="utf-8").read())
        # Ensure the old metadata is visible even though frontmatter is replaced
        meta = f"**ID:** {e['id']}  ·  **Category:** {cat}  ·  **Tags:** {', '.join(e.get('tags', []))}\n\n"
        if body.startswith("# "):
            first, rest = body.split("\n", 1)
            body = first + "\n\n" + meta + rest.lstrip("\n")
        else:
            body = meta + body
        body = body.rstrip() + "\n" + TITANIUM_BLOCK
        name = make_name(e)
        if name in used:
            dup += 1
            k = 2
            stem = name[:60]
            while f"{stem}-{k}" in used:
                k += 1
            name = f"{stem}-{k}"
        used.add(name)
        desc = make_desc(e)
        write_skill(skills_dir, name, desc, body)
        counts[cat] = counts.get(cat, 0) + 1
        ne = dict(e)
        ne["name"] = name
        ne["title"] = (e.get("title") or "").replace('"', "'")
        ne["file"] = f"skills/{name}/SKILL.md"
        new_entries.append(ne)
        if (i + 1) % 1500 == 0:
            print("converted", i + 1, flush=True)

    # Agent skills
    write_skill(skills_dir, "titanium-hunt-protocol",
                "Any-model elite bug bounty operator protocol (Titanium). Load this first on every hunt so any LLM — frontier or small — operates like the strongest model: evidence-first loop, hypothesis ranking, self-critique gates, P3→P1 chaining, adaptive retries, zero hallucination and a strict finding contract.",
                TITANIUM_FULL.split("---\n", 2)[2])
    write_skill(skills_dir, "roxx-arsenal-navigator",
                "How any model finds and uses the 10,000+ skill library (real SKILL.md files under ~/.roxx-slave/arsenal/skills/<name>/SKILL.md). Use at the start of every hunt to load the right stack, workflow, CWE, OWASP, payload, WSTG and CVE skill files and activate them for OpenCode.",
                NAVIGATOR.split("---\n", 2)[2])
    for aid, aname, atitle, asum, atags in [
        ("AGENT-titanium-hunt-protocol", "titanium-hunt-protocol", "Titanium Hunt Protocol — any-model elite operator loop",
         "Evidence-first elite hunt protocol: observe, hypothesize, probe, verify, chain, adapt, report.", ["agent", "protocol", "any-model", "elite"]),
        ("AGENT-roxx-arsenal-navigator", "roxx-arsenal-navigator", "ROXX Arsenal Navigator — find and load 10,000+ skills",
         "Use the roxx-arsenal CLI to search, show and activate skills for any target or technology.", ["agent", "arsenal", "navigator", "skills"]),
    ]:
        new_entries.append({"id": aid, "name": aname, "title": atitle, "category": "agent",
                            "tags": atags, "summary": asum, "file": f"skills/{aname}/SKILL.md"})
        counts["agent"] = counts.get("agent", 0) + 1

    out = {"name": "ROXX Arsenal", "version": "3.0.0", "format": "agent-skills",
           "total": len(new_entries), "counts": counts, "entries": new_entries}
    with open(os.path.join(DST, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    with open(os.path.join(DST, "PROTOCOL.md"), "w", encoding="utf-8") as f:
        f.write(TITANIUM_FULL)
    with open(os.path.join(DST, "README.md"), "w", encoding="utf-8") as f:
        f.write("""# ROXX Arsenal v3 — real Agent Skills

Every skill is a folder named after the skill it is used for, containing a real `SKILL.md`
with YAML frontmatter (`name`, `description`) and an any-model **Titanium Protocol** block.

```
arsenal/
  manifest.json                 # all skills: id, name, title, category, tags, summary, file
  PROTOCOL.md                   # full Titanium Hunt Protocol
  skills/<skill-name>/SKILL.md  # 100,000 skills
```

Categories: `agent` (protocol + navigator), `cwe`, `wstg`, `owasp-*`, `payload`, `stack`,
`workflow`, `cve` (CVE hunt briefs, 2020–2026).

```bash
roxx-arsenal stats
roxx-arsenal search wordpress sqli
roxx-arsenal show titanium-hunt-protocol
roxx-arsenal activate stack-wordpress   # symlink into ~/.config/opencode/skills/
roxx-evolve                              # learn new CVEs (CISA KEV + NVD) as new SKILL.md files
```
""")
    print("DONE total=", len(new_entries), "counts=", counts, "dedup=", dup)


if __name__ == "__main__":
    main()
