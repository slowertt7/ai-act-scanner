# AI Act Scanner

> Open-source EU AI Act compliance scanner for LLM applications — **compliance-as-code** for prompts, model configs and data flows. Wraps `Main.exe` as its AI engine.

[![License: EUPL-1.2](https://img.shields.io/badge/License-EUPL--1.2-blue.svg)](LICENSE)
[![CI](https://github.com/OWNER/REPO/actions/workflows/ci.yml/badge.svg)](https://github.com/OWNER/REPO/actions/workflows/ci.yml)

## Quick Start

```bash
python src/ai_act_scanner/cli.py . --format md
python src/ai_act_scanner/cli.py . --format sarif --out ai-act-report.sarif --fail-on high$repo    = "$([Environment]::GetFolderPath('Desktop'))\ai-act-scanner"
$version = "0.1.0"
$stage   = "$env:TEMP\ai-act-scanner-$version"
$outZip  = "$env:USERPROFILE\Desktop\ai-act-scanner-v$version-win-x64.zip"

# чистим stage
if (Test-Path $stage) { Remove-Item $stage -Recurse -Force }
New-Item -ItemType Directory -Force "$stage\rules" | Out-Null

# копируем то, что нужно пользователю
Copy-Item "$repo\native\win-x64\ai-act-scanner.exe" "$stage\" -Force
Copy-Item "$repo\native\win-x64\libcurl.dll"        "$stage\" -Force
if (Test-Path "$repo\config\gup.xml") {
    Copy-Item "$repo\config\gup.xml" "$stage\" -Force
}
Copy-Item "$repo\rules\ai_act_rules.json" "$stage\rules\" -Force
Copy-Item "$repo\LICENSE"                 "$stage\" -Force

# SHA256SUMS
Get-FileHash "$stage\ai-act-scanner.exe","$stage\libcurl.dll" -Algorithm SHA256 |
  ForEach-Object { "$($_.Hash.ToLower())  $(Split-Path $_.Path -Leaf)" } |
  Set-Content "$stage\SHA256SUMS.txt" -Encoding ascii

# README.txt для пользователя
@'
AI Act Scanner v0.1.0 (Windows x64)

1. Распакуйте этот архив в любую папку (например, C:\Tools\ai-act-scanner)
2. Запустите ai-act-scanner.exe
3. Если Windows покажет "Windows protected your PC":
   - Нажмите "More info" -> "Run anyway"

Не удаляйте libcurl.dll — он должен лежать рядом с ai-act-scanner.exe.

Требования: Windows 10/11 x64.
Лицензия: EUPL-1.2 (см. LICENSE).