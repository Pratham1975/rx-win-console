#!/usr/bin/env bash
# Build the self-contained Windows console from source (Linux/macOS/WSL with .NET 8 SDK).
set -euo pipefail
cd "$(dirname "$0")"
dotnet publish -c Release -r win-x64 --self-contained true -o publish --nologo
ls -lh publish/ROXX-Slave-Console.exe
