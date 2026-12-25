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
echo "[*] Extracting embedded payload (repo + 1,264-skill arsenal)…"
tar -xzf "$HERE/Assets/roxx-payload.tar.gz" -C "$TMP"
cd "$TMP"
echo "[*] Running ROXX installer…"
if [[ -n "$KEY" ]]; then bash install.sh --key "$KEY" --non-interactive; else bash install.sh --non-interactive; fi
echo "[*] Installing the ROXX arsenal…"
mkdir -p "$HOME/.roxx-slave" "$HOME/.local/bin"
rm -rf "$HOME/.roxx-slave/arsenal"
cp -r roxx-arsenal "$HOME/.roxx-slave/arsenal"
install -m 755 roxx-arsenal-cli.sh "$HOME/.local/bin/roxx-arsenal"
echo "[✓] Done. Launch: opencode   |   roxx-start   |   roxx-arsenal search ssti"
