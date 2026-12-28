<div align="center">

# ☠ ROXX'S SLAVE — Operator Console

**Self-evolving AI security infrastructure for Windows + WSL.**

[![Windows](https://img.shields.io/badge/Windows-10%2F11-0078D4?style=for-the-badge&logo=windows&logoColor=white)](#-windows--one-click-exe)
[![WSL](https://img.shields.io/badge/WSL2-Ubuntu-E95420?style=for-the-badge&logo=ubuntu&logoColor=white)](#-wsl--linux-one-command)
[![Skills](https://img.shields.io/badge/ARSENAL-100%2C000_SKILLS-E50914?style=for-the-badge&logo=hackthebox&logoColor=white)](#-the-100000-skill-arsenal)
[![Release](https://img.shields.io/github/v/release/mihirshishulkar-SCOPEX/roxx-windows-console?style=for-the-badge&color=E50914)](https://github.com/mihirshishulkar-SCOPEX/roxx-windows-console/releases/latest)

**One click. Create account. Run it. — the dead beast is armed.**

[Download EXE](../../releases/latest) · [WSL repo](https://github.com/mihirshishulkar-SCOPEX/roxx-opencode-setup) · [Website](https://mihirshishulkar.lovable.app)

</div>

---

## ⚡ What is this?

**ROXX'S SLAVE Operator Console** is a native Windows desktop app (WPF, self-contained `.exe` — no runtime install needed) that turns a clean Windows machine into a fully armed AI-assisted security research workstation.

- **WSL2 bootstrapper built in** — enables WSL, installs Ubuntu, provisions sudo, extracts the embedded stack and runs the installer. You just approve UAC.
- **AI engine with model selection** — bring **any provider, any key, any model**: OpenRouter, Anthropic, OpenAI, Google Gemini, Groq, DeepSeek, Mistral, xAI, Together, Fireworks, Cerebras, Ollama local, or any OpenAI-compatible endpoint. Keys are injected into WSL as environment variables.
- **100,000-skill arsenal embedded** — offline, searchable, model-agnostic knowledge base (CWE · OWASP WSTG · OWASP Top 10 / API / LLM / Mobile · tech stacks · payloads · workflows).
- **25-phase hunt engine** — subdomain enum → crawl → JS analysis → injection → auth bypass → IDOR → cloud → ATO chains → race → reporting.
- **Self-healing + auto-update** — `roxx-healer` repairs the environment; `roxx-update` pulls the latest release.
- **Live console + hunt launcher + dashboard** — everything in one dark, blood-red operator console.

> ⚠️ **Authorized security testing only.** Use this toolkit solely against systems you own or have explicit permission to test. You are responsible for your actions.

---

## 🖥 Windows — one-click EXE

1. Download **`ROXX-Slave-Console.exe`** from the [latest release](../../releases/latest).
2. Run it (no installation, no .NET runtime required — the exe is self-contained).
3. **Create your operator account** (name, email, optional provider key — not needed for ROXX Free). Local only — nothing leaves your machine.
4. **AI Engine** → pick provider + model, paste your API key, **Save & Set Active**.
5. **Deploy** → **⚡ AUTO-INSTALL EVERYTHING**. Approve the UAC prompt. First run can ask for a reboot — restart and click again.
6. **Hunt** → enter an in-scope target → **🎯 LAUNCH HUNT**. Or open the ROXX terminal and let the engine run.

```
ROXX-Slave-Console.exe  (v1.0.4 · ~108 MB · win-x64 · self-contained)
```

What the Deploy button actually does:
```
Windows Subsystem for Linux (WSL2)  →  wsl --install -d Ubuntu
        ↓
Passwordless sudo bootstrap for the WSL user
        ↓
Embedded payload → ~/roxx-installer (installer + 100,000 skills)
        ↓
bash prereq.sh --yes                 (separate prerequisites command: packages + Node + Go)
        ↓
bash install.sh --non-interactive    (plain OpenCode + auto error solving + 12+ tool toolchain + hunt engine)
        ↓
Arsenal → ~/.roxx-slave/arsenal   ·   CLI → ~/.local/bin/roxx-arsenal
        ↓
Optional provider keys → ~/.roxx-slave/providers.env   (sourced from ~/.bashrc)
        ↓
STACK ARMED ☠
```

---

## 🐧 WSL / Linux — one command

The same tool is **clonable and runnable directly inside WSL or any Linux box**:

```bash
git clone https://github.com/mihirshishulkar-SCOPEX/roxx-windows-console
cd roxx-windows-console
bash install-in-wsl.sh            # plain OpenCode + auto error solving; run prereq step inside
```

That extracts the embedded payload (installer + 100,000-skill arsenal), runs the installer, installs the arsenal to `~/.roxx-slave/arsenal`, and puts `roxx-arsenal` on your PATH.

Then:

```bash
opencode                          # launch the AI engine (theme + brain preloaded)
roxx-start                        # tmux launcher for plain OpenCode + ROXX shell
roxx-arsenal search ssti          # search 100,000 skills offline
roxx-arsenal show CWE-79          # read a skill
roxx-heal                         # repair the environment
```

> The full WSL-side stack lives in the companion repo: [**roxx-opencode-setup**](https://github.com/mihirshishulkar-SCOPEX/roxx-opencode-setup).

---

## 📚 The 100,000-skill arsenal — real `SKILL.md` skills

| Category | Count | What it contains |
|---|---:|---|
| **CVE briefs** | 98,734 | Full CVE hunt briefs from the 453,800-CVE ROXX CVE Vault — CVE id, CVSS, CWE, description and hunt checklist. |
| **CWE** | 957 | One skill per MITRE CWE weakness — description, where it shows up, detection methods, impact, remediation, test checklist. |
| **WSTG** | 122 | OWASP Web Security Testing Guide test cases, parsed into actionable checklists. |
| **OWASP** | 40 | Top 10:2021 · API Security Top 10:2023 · Top 10 for LLM Apps · Mobile Top 10. |
| **Stacks** | 63 | WordPress, Drupal, Laravel, Django, FastAPI, Rails, Spring Boot, Next.js, GraphQL, Kubernetes, AWS/GCP/Azure, Jenkins, Jira, SharePoint, Keycloak, Firebase, vCenter, F5, Citrix and more. |
| **Workflows** | 46 | End-to-end hunts: recon, auth, access control, injection, cache, cloud, AI/LLM agents, mobile, reporting, chaining. |
| **Payloads** | 36 | Curated payload playbooks: XSS, SQLi, NoSQLi, SSTI, SSRF, XXE, deserialization, JWT, OAuth, GraphQL, smuggling, race conditions, WAF bypass and more. |
| **Agent / protocol** | 2 | `titanium-hunt-protocol` (any-model elite loop) + `roxx-arsenal-navigator` (how any model loads the right skill). |

Every skill is a **real Agent Skill**: a folder named after the skill it is used for, containing `SKILL.md` with YAML frontmatter (`name`, `description`), a hunt checklist and the any-model **Titanium Protocol** block. Search from the app (**Arsenal** tab) or the CLI:

```bash
roxx-arsenal stats
roxx-arsenal search jwt oauth
roxx-arsenal show titanium-hunt-protocol
roxx-arsenal show stack-wordpress
roxx-arsenal show cwe-79
roxx-arsenal activate titanium-hunt-protocol   # symlink into ~/.config/opencode/skills/
```

Folder layout inside WSL:

```
~/.roxx-slave/arsenal/
├── manifest.json                 # every skill: name, id, category, tags, summary, file
├── PROTOCOL.md                   # full Titanium Hunt Protocol
├── README.md
└── skills/<skill-name>/SKILL.md  # 100,000 real skills (skills/<name>/SKILL.md format)
```

---

## ⚡ Titanium Protocol — any model hunts like the strongest

Every `SKILL.md` carries the any-model execution block, and the full protocol ships as a real skill (`skills/titanium-hunt-protocol/SKILL.md`), copied to `~/.roxx-slave/brain/TITANIUM_PROTOCOL.md` and auto-loaded into every OpenCode session. It forces the loop:

**OBSERVE → HYPOTHESIZE → PROBE → VERIFY → CHAIN → ADAPT → REPORT**

with verification gates, self-critique before every claim, a 3-variant retry budget, retrieval over recall (`roxx-arsenal` / `roxx-cve`) and zero-hallucination rules. DeepSeek, Qwen, Llama, Gemini, GPT, Claude or a local Ollama model all operate like an elite frontier hunter — any model, any provider key.

---

## 🛡 The ROXX CVE Vault — every CVE, offline

Every published CVE from the NVD feeds, packed into a compact per-year compressed vault with a full search CLI:

```bash
bash cve-vault/install-cve-vault.sh     # downloads the vault release asset into ~/.roxx-slave/cve-vault
roxx-cve stats                          # totals, date range, severity + year breakdown
roxx-cve search log4j --sev CRITICAL    # full-text search across every CVE
roxx-cve search deserialization --cwe CWE-502 --year 2025
roxx-cve get CVE-2021-44228             # full record: score, CWE, date, description
roxx-cve recent --limit 20              # newest CVEs in the vault
```

Each record carries: `id`, `sev`, `score` (CVSS), `cwe[]`, `date`, `desc`. Data source: NVD CVE JSON feeds (via `fkie-cad/nvd-json-data-feeds`), rebuilt on release. The builder is included, so you can refresh the vault any time:

```bash
python3 cve-vault/build_cve_vault.py /path/to/CVE-all.json.xz cve-vault/
```

---

## ♻️ Self-evolving — `roxx-evolve`

The arsenal grows by itself. `roxx-evolve` (installed to `~/.local/bin/roxx-evolve`) pulls the newest **CISA KEV** entries and **NVD** critical/high CVEs, writes a fresh hunt brief for every new CVE into `skills/<cve-id>/SKILL.md` (real Agent Skill folders), and updates `manifest.json`:

```bash
roxx-evolve            # fetch CISA KEV + NVD recent → add new CVE skills
roxx-evolve --check    # count what's new without writing
roxx-evolve --stats    # current arsenal totals
```

The Windows console ships `roxx-evolve` inside its payload and tries the feeds on deploy. Pair it with the AI agent: every new CVE can be enriched with fresh web research (`websearch "<CVE> PoC"`) and new verified techniques appended to the skill file — self-healing via `roxx-heal`, self-expanding via `roxx-evolve`.

---

## 🧠 AI Engine — ROXX Free by default · any model, any key optional

| Provider | Env var injected into WSL | Default model |
|---|---|---|
| **ROXX Free (managed)** | — (OpenCode handles auth) | `opencode/deepseek-v4.1-flash-free` |
| OpenRouter | `OPENROUTER_API_KEY` | `anthropic/claude-sonnet-4.5` |
| Anthropic | `ANTHROPIC_API_KEY` | `claude-sonnet-4-5` |
| OpenAI | `OPENAI_API_KEY` | `gpt-5` |
| Google Gemini | `GEMINI_API_KEY` | `gemini-2.5-pro` |
| Groq | `GROQ_API_KEY` | `llama-4-maverick-17b-128e-instruct` |
| DeepSeek | `DEEPSEEK_API_KEY` | `deepseek-chat` |
| Mistral AI | `MISTRAL_API_KEY` | `mistral-large-latest` |
| xAI | `XAI_API_KEY` | `grok-4` |
| Together AI | `TOGETHER_API_KEY` | `meta-llama/Llama-4-Maverick-17B-128E-Instruct-Turbo` |
| Fireworks | `FIREWORKS_API_KEY` | `accounts/fireworks/models/llama-v3p1-405b-instruct` |
| Cerebras | `CEREBRAS_API_KEY` | `llama-4-maverick-17b-128e-instruct` |
| Ollama (local) | `OLLAMA_HOST` | `qwen3-coder:30b` |
| Custom OpenAI-compatible | `CUSTOM_API_KEY` + `OPENAI_BASE_URL` | your endpoint |

- Model is whatever **you** type — the console does not lock you to a vendor.
- Keys live in `%AppData%\RoxxSlave\providers.json` (local) and are exported to `~/.roxx-slave/providers.env` inside WSL (chmod 600).
- The active selection is written to `~/.roxx-slave/active-engine.json` and exported as `ROXX_ACTIVE_PROVIDER` / `ROXX_ACTIVE_MODEL`.

---

## 🗂 Repo layout

```
roxx-windows-console/
├── ROXX-Slave-Console.exe         ← release asset (not committed — download from Releases)
├── App.xaml / App.xaml.cs         ← WPF theme (blood-red on black)
├── MainWindow.xaml / .xaml.cs     ← the console UI + WSL orchestration
├── Models.cs                      ← profile, provider presets, manifest models
├── RoxxSlave.csproj               ← .NET 8 WPF single-file project
├── Assets/
│   ├── icon.ico, icon.png
│   ├── manifest.json              ← 100,000-skill index
│   └── roxx-payload.tar.gz        ← embedded installer + arsenal payload
├── arsenal-gen/                   ← generator: CWE + WSTG + OWASP + payloads + stacks + workflows
├── install-in-wsl.sh              ← clonable WSL/Linux installer
├── roxx-arsenal-cli.sh            ← `roxx-arsenal` search CLI
├── build.sh                       ← dotnet publish helper
└── docs/                          ← cover art & extras
```

---

## 🛠 Build from source

Requirements: **.NET 8 SDK** (Linux/macOS/Windows or WSL). Cross-compiling from Linux works:

```bash
bash build.sh
# → publish/ROXX-Slave-Console.exe  (self-contained, single file, win-x64)
```

Regenerate the arsenal (needs the MITRE CWE CSV + OWASP WSTG markdown in `/tmp/opencode`):

```bash
python3 arsenal-gen/build_arsenal.py
```

The build embeds `Assets/manifest.json` + `Assets/roxx-payload.tar.gz` into the exe, so the shipped `.exe` carries the full installer + 100,000 skills inside it.

---

## 🔐 Privacy & safety

- **Local only.** Operator profile, provider configs, and logs stay on your machine. No telemetry.
- **Keys are yours.** Stored in `%AppData%\RoxxSlave\providers.json` and injected into WSL at deploy time.
- **Authorized scopes only.** The arsenal, payloads and hunt engine are for sanctioned security testing, CTFs and bug bounty programs. Never test without permission.
- **Minimal proof.** Every skill includes a rules-of-engagement block: prove impact with the smallest request, never retain user data, disclose responsibly.

---

<div align="center">

**Built by [Mihir Shishulkar](https://mihirshishulkar.lovable.app) — MSRC Special Mention · CVE-2026-105680 · Founder @ Scope X**

*Find what scanners miss. ☠*

</div>

---

## 🎨 ROXX Aurora UI + ROXX Free default engine (v1.0.4)

- **Default engine: ROXX Free (managed)** — the console ships running on free hosted models (`opencode/deepseek-v4.1-flash-free`, `opencode/big-pickle`, `opencode/hy4-flash-free`, `opencode/nemotron-3.5-lightning-free`) with authentication fully handled by the engine. **No API keys required.** Optional bring-your-own-key providers remain available in AI Engine.
- **ROXX Aurora UI** — redesigned palette: deep indigo surfaces, cyan→violet→crimson gradients, colored stat cards, glowing hero, gradient nav, cyan focus states. The user-facing brand stays **ROXX'S SLAVE**.

## 📌 Project status — 92% complete (v1.0.4)

**All known launch blockers are fixed.** v1.0.4 ships the expanded **100,000-skill ROXX Arsenal (manifest v5.0.0, 98,734 CVE briefs)**, plain OpenCode (no gateway/proxy), the separate `prereq.sh` prerequisites command, a genuinely auto-error-solving installer, refreshed embedded payload, and the WIC-compatible icon — verified launching on Windows 11 with title `ROXX'S SLAVE - Operator Console`.

| Area | State |
|---|---|
| Windows WPF console (self-contained .exe, WSL2 bootstrap, 14 providers, deploy/hunt/account/logs) | ✅ shipped (95%) |
| `roxx-agent` — Kali WSL terminal console (curses TUI, 6 pages + live dock) | ✅ shipped |
| ROXX Arsenal — 100,000 real `SKILL.md` skills + manifest | ✅ shipped |
| ROXX CVE Vault — 453,800 CVEs offline + `roxx-cve` | ✅ shipped |
| `roxx-evolve` — daily CISA KEV + NVD learner (cron 08:00 IST) | ✅ shipped |
| Titanium any-model hunt protocol + enhanced ROXX ABYSS OpenCode theme | ✅ shipped |
| Next 8%: broader Windows test matrix, CI, more payload playbooks, docs polish | 🔄 open |

**🤝 Want to collaborate?** AppSec hunters, WPF/TUI engineers, detection-content authors and automation builders are welcome — open an issue/PR or DM me on LinkedIn.

