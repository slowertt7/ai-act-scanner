# AI Act Scanner — EU AI Act & UK AI Compliance Scanner for LLM Apps

> **Open-source compliance-as-code scanner for the EU AI Act and UK AI obligations.** Scan prompts, LLM configs, source code and data flows against **Art. 5, Art. 6 / Annex III, Art. 10–15, Art. 50** and **GDPR / UK GDPR**. Outputs Markdown, JSON and **SARIF** for GitHub Code Scanning. Local-first and offline-capable. Windows x64 release included.

[![EU AI Act](https://img.shields.io/badge/EU%20AI%20Act-compliance%20scanner-blue)](https://github.com/slowertt7/ai-act-scanner)
[![UK AI](https://img.shields.io/badge/UK%20AI-ready-green)](https://github.com/slowertt7/ai-act-scanner)
[![License: EUPL-1.2](https://img.shields.io/badge/License-EUPL--1.2-blue.svg)](LICENSE)
[![CI](https://github.com/slowertt7/ai-act-scanner/actions/workflows/ci.yml/badge.svg)](https://github.com/slowertt7/ai-act-scanner/actions/workflows/ci.yml)
[![GitHub release](https://img.shields.io/github/v/release/slowertt7/ai-act-scanner)](https://github.com/slowertt7/ai-act-scanner/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/slowertt7/ai-act-scanner/total)](https://github.com/slowertt7/ai-act-scanner/releases)

---

## Download for Windows

| Platform | Download |
|---|---|
| **Windows 10/11 x64** | **[Download latest release](https://github.com/slowertt7/ai-act-scanner/releases/latest)** |

### How to run

1. Download `ai-act-scanner-v0.1.0-win-x64.zip` from [Releases](https://github.com/slowertt7/ai-act-scanner/releases/latest)
2. Extract the archive to any folder (e.g. `C:\Tools\ai-act-scanner`)
3. Run `ai-act-scanner.exe`
4. If Windows shows *"Windows protected your PC"* → **More info → Run anyway**

> Keep `libcurl.dll` next to `ai-act-scanner.exe`.  
> Verify integrity with `SHA256SUMS.txt` inside the archive.

```powershell
Get-FileHash .\ai-act-scanner.exe -Algorithm SHA256
