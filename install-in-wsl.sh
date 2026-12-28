#!/usr/bin/env bash
# ROXX'S SLAVE — direct WSL/Linux installer (same payload as the Windows console).
# Usage: bash install-in-wsl.sh [--key sk-OMNIROUTE_KEY]
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
KEY=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --key) KEY="${2:-}"; shift ;;
    *) KEY="$1" ;;
  esac
  shift
done
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
echo "[*] Extracting embedded payload (repo + 50,000 real SKILL.md skills + Titanium Protocol)…"
tar -xzf "$HERE/Assets/roxx-payload.tar.gz" -C "$TMP"
cd "$TMP"
echo "[*] Running ROXX installer…"
if [[ -n "$KEY" ]]; then bash install.sh --key "$KEY" --non-interactive; else bash install.sh --non-interactive; fi
echo "[*] Verifying ROXX arsenal + any-model Titanium Protocol…"
test -d "$HOME/.roxx-slave/arsenal/skills/titanium-hunt-protocol" || { mkdir -p "$HOME/.roxx-slave/arsenal"; cp -a arsenal/. "$HOME/.roxx-slave/arsenal/"; }
for c in roxx-arsenal roxx-evolve roxx-cve; do install -m 755 "scripts/$c" "$HOME/.local/bin/$c"; done
for s in titanium-hunt-protocol roxx-arsenal-navigator; do mkdir -p "$HOME/.config/opencode/skills/$s"; cp -f "$HOME/.roxx-slave/arsenal/skills/$s/SKILL.md" "$HOME/.config/opencode/skills/$s/SKILL.md"; done
echo "  skills: $(find "$HOME/.roxx-slave/arsenal/skills" -name SKILL.md 2>/dev/null | wc -l) SKILL.md files"
if [[ "${ROXX_SKIP_CVE_VAULT:-0}" != "1" && -f "$HERE/cve-vault/install-cve-vault.sh" ]]; then
  echo "[*] Installing every-CVE vault (roxx-cve)…"
  bash "$HERE/cve-vault/install-cve-vault.sh" || echo "[!] CVE vault download skipped — run cve-vault/install-cve-vault.sh later"
fi
echo "[✓] Done. Launch: opencode   |   roxx-start   |   roxx-arsenal search ssti   |   roxx-cve search log4j"
