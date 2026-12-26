#!/usr/bin/env python3
"""EU AI Act scanner + Main.exe wrapper."""
from __future__ import annotations
import argparse, json, os, re, subprocess, sys
from pathlib import Path

VERSION = "0.1.0"
EXTS = {".py",".ts",".tsx",".js",".jsx",".json",".yaml",".yml",".toml",".md",".txt",".env",".xml",".ini",".cfg",".conf",".sql",".go",".rs",".java"}
SKIP = {".git","node_modules","dist","build",".venv","venv","__pycache__","native","legacy"}

def load_rules(p: Path):
    return json.loads(p.read_text(encoding="utf-8")).get("rules", [])

def scan(root: Path, rules):
    out = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP]
        for fn in fns:
            p = Path(dp) / fn
            if p.suffix.lower() not in EXTS and not fn.startswith(".env"):
                continue
            try:
                if p.stat().st_size > 2 * 1024 * 1024: continue
                txt = p.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            for r in rules:
                for m in re.finditer(r["pattern"], txt, re.I | re.M):
                    line = txt.count("\n", 0, m.start()) + 1
                    out.append({"rule_id": r["id"], "article": r["article"], "severity": r["severity"],
                                "title": r["title"], "file": str(p.relative_to(root)).replace("\\","/"),
                                "line": line, "match": m.group(0)[:120], "remediation": r["remediation"]})
    return out

def posture(findings):
    if any(f["rule_id"].startswith("AIA-ART5") for f in findings): return "PROHIBITED_OR_BLOCKER"
    if any(f["severity"] == "high" for f in findings): return "HIGH_RISK_REVIEW"
    if findings: return "TRANSPARENCY_REVIEW"
    return "NO_OBVIOUS_RED_FLAGS"

def to_md(findings, root):
    lines = ["# EU AI Act Compliance Report", "", f"**Target:** `{root}`",
             f"**Posture:** `{posture(findings)}`", f"**Findings:** {len(findings)}", ""]
    if not findings:
        lines.append("No matches.")
    for f in findings:
        lines += [f"### [{f['severity'].upper()}] {f['rule_id']} — {f['title']}",
                  f"- **Article:** {f['article']}",
                  f"- **Location:** `{f['file']}:{f['line']}`",
                  f"- **Match:** `{f['match']}`",
                  f"- **Remediation:** {f['remediation']}", ""]
    return "\n".join(lines)

def to_sarif(findings):
    rules = {}
    for f in findings:
        rules.setdefault(f["rule_id"], {"id": f["rule_id"], "name": f["title"],
            "shortDescription": {"text": f"{f['article']} — {f['title']}"},
            "help": {"text": f["remediation"]}, "properties": {"article": f["article"], "severity": f["severity"]}})
    lvl = {"critical":"error","high":"error","medium":"warning","low":"note"}
    res = [{"ruleId": f["rule_id"], "level": lvl.get(f["severity"],"warning"),
            "message": {"text": f"[{f['article']}] {f['title']} — {f['remediation']}"},
            "locations": [{"physicalLocation": {"artifactLocation": {"uri": f["file"]},
                          "region": {"startLine": f["line"], "snippet": {"text": f["match"]}}}}]} for f in findings]
    return {"$schema":"https://json.schemastore.org/sarif-2.1.0.json","version":"2.1.0",
            "runs":[{"tool":{"driver":{"name":"ai-act-scanner","version":VERSION,"rules":list(rules.values())}},"results":res}]}

def call_main_exe(exe: Path, target: Path, extra):
    if not exe.exists():
        return None, f"Main.exe not found: {exe}"
    try:
        r = subprocess.run([str(exe)] + extra + [str(target)], capture_output=True, timeout=300)
        return {"exitCode": r.returncode, "stdout": r.stdout.decode("utf-8","ignore")[:20000],
                "stderr": r.stderr.decode("utf-8","ignore")[:4000]}, None
    except Exception as e:
        return None, str(e)

def main():
    ap = argparse.ArgumentParser(prog="ai-act-scan")
    ap.add_argument("target", nargs="?", default=".")
    ap.add_argument("--rules", default=None)
    ap.add_argument("--format", choices=["md","json","sarif"], default="md")
    ap.add_argument("--out", default=None)
    ap.add_argument("--fail-on", choices=["critical","high","medium","low","none"], default="none")
    ap.add_argument("--native", action="store_true", help="also run Main.exe on target")
    ap.add_argument("--native-args", default="", help="extra args for Main.exe, space-separated")
    a = ap.parse_args()

    here = Path(__file__).resolve()
    root = here.parent.parent.parent
    rules_path = Path(a.rules) if a.rules else (root / "rules" / "ai_act_rules.json")
    if not rules_path.exists():
        print(f"Rules not found: {rules_path}", file=sys.stderr); return 2
    target = Path(a.target).resolve()

    findings = scan(target, load_rules(rules_path))
    native_info = None
    if a.native:
        exe = root / "native" / "win-x64" / "Main.exe"
        extra = a.native_args.split() if a.native_args else []
        native_info, err = call_main_exe(exe, target, extra)
        if err:
            print(f"[native] {err}", file=sys.stderr)

    if a.format == "md":
        out = to_md(findings, target)
        if native_info:
            out += "\n\n## Native (Main.exe) output\n\n```\n" + (native_info["stdout"] or "") + "\n```\n"
    elif a.format == "json":
        out = json.dumps({"target": str(target), "summary": {"posture": posture(findings), "total": len(findings)},
                          "findings": findings, "native": native_info}, ensure_ascii=False, indent=2)
    else:
        out = json.dumps(to_sarif(findings), ensure_ascii=False, indent=2)

    if a.out:
        Path(a.out).write_text(out, encoding="utf-8"); print(f"Written: {a.out}", file=sys.stderr)
    else:
        print(out)

    order = ["none","low","medium","high","critical"]
    if a.fail_on != "none" and findings:
        if any(order.index(f["severity"]) >= order.index(a.fail_on) for f in findings): return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())