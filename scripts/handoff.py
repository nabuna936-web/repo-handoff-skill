"""Read-only project inventory and evidence-based delivery report. Python 3.11+."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys

from report_view import render

SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", ".next", "dist", "build", "coverage"}
PRIVATE = {".env", "auth.json", "credentials.json", "preferences.json"}
TEXT = {".py", ".js", ".ts", ".tsx", ".jsx", ".json", ".md", ".txt", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".html", ".css", ".ps1"}
TOKENS = [
    re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,})"),
    re.compile(r"\bsk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{24,}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]
MAX_FILE = 2 * 1024 * 1024


def scan(root, output=None):
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError("Project directory does not exist.")
    output = Path(output).resolve() if output else None
    result = {"schema_version": 1, "project": root.name, "files": [], "findings": [],
              "omitted": [], "commands": {}, "evidence": [],
              "limits": ["Does not run tests or certify security.", "Inventory is not a source-code archive."]}
    candidates = []
    for directory, folders, files in os.walk(root, followlinks=False):
        current = Path(directory)
        folders[:] = sorted(name for name in folders if name not in SKIP
                            and not (current/name).is_symlink()
                            and (not output or (current/name).resolve() != output))
        candidates.extend(current/name for name in sorted(files))
        if len(candidates) > 5000:
            raise ValueError("Project exceeds 5000 candidate files. Select a smaller project directory.")
    for path in candidates:
        rel = path.relative_to(root)
        if any(part in SKIP for part in rel.parts):
            continue
        if output and (path == output or output in path.parents):
            continue
        if path.is_symlink() or not path.resolve().is_relative_to(root):
            result["omitted"].append({"path": rel.as_posix(), "reason": "symlink"})
            continue
        if not path.is_file():
            continue
        name = rel.as_posix()
        if path.name in PRIVATE or path.name.startswith(".env.") or path.suffix in {".pem", ".key", ".p12", ".sqlite", ".db", ".jsonl"}:
            result["omitted"].append({"path": name, "reason": "potential private data"})
            continue
        size = path.stat().st_size
        if size > MAX_FILE:
            result["omitted"].append({"path": name, "reason": "exceeds 2 MiB"})
            continue
        data = path.read_bytes()
        item = {"path": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        result["files"].append(item)
        if path.suffix.lower() not in TEXT or b"\0" in data:
            continue
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            continue
        for line_no, line in enumerate(text.splitlines(), 1):
            if any(pattern.search(line) for pattern in TOKENS):
                result["findings"].append({"severity": "review", "path": name, "line": line_no,
                                           "message": "Potential credential marker. Value intentionally omitted."})
        if rel.as_posix() == "package.json":
            try:
                package = json.loads(text)
                scripts = package.get("scripts", {})
                if isinstance(scripts, dict):
                    result["commands"] = {str(k): "npm run " + str(k) for k in scripts if re.fullmatch(r"[A-Za-z0-9:_-]+", str(k))}
            except (ValueError, AttributeError):
                result["findings"].append({"severity": "review", "path": name, "line": 0,
                                           "message": "package.json could not be parsed."})
    names = {f["path"].lower() for f in result["files"]}
    result["checklist"] = [
        {"name": "启动说明", "status": "present" if any(p.startswith("readme") for p in names) else "missing"},
        {"name": "授权说明", "status": "present" if any(p in {"license", "license.md", "license.txt"} for p in names) else "missing"},
        {"name": "运行测试", "status": "unverified"},
        {"name": "用户验收", "status": "unverified"},
        {"name": "部署与恢复", "status": "unverified"},
    ]
    return result


def add_evidence(report, path):
    if not path:
        return
    value = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(value, list):
        raise ValueError("Evidence must be a JSON list.")
    allowed = {"passed", "failed", "unverified"}
    for record in value:
        if not isinstance(record, dict) or record.get("status") not in allowed or not isinstance(record.get("name"), str):
            raise ValueError("Every evidence record needs name and status.")
        # No command is executed. Evidence is explicitly user-supplied.
        report["evidence"].append({"name": record["name"], "status": record["status"],
                                   "source": str(record.get("source", "")),
                                   "provenance": "user-supplied, not independently executed"})


def write_report(report, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    (output/"report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    cards = [("已编目文件", len(report["files"])), ("需人工核查", len(report["findings"])), ("未验证验收项", 3)]
    rows = [[row["name"], row["status"], "有文件不等于已验收"] for row in report["checklist"]]
    rows += [[e["name"], e["status"], e["provenance"] + " · " + e["source"]] for e in report["evidence"]]
    rows += [[f["path"] + ":" + str(f["line"]), "review", f["message"]] for f in report["findings"]]
    (output/"index.html").write_text(render("软件交付验收报告", cards, ["检查项", "状态", "证据与说明"], rows,
                                           "文件与证据记录不等于测试通过。本工具不会运行项目代码。"), encoding="utf-8")
    manifest = "\n".join(f'{item["sha256"]}  {item["path"]}' for item in report["files"])
    (output/"SHA256SUMS.txt").write_text(manifest+"\n", encoding="utf-8")
    md = ["# 项目交付清单", "", "项目　"+report["project"], "",
          "本报告仅描述本次扫描和提供的证据，不表示项目已通过测试或安全审计。", "",
          "## 验收项目", ""]
    for row in report["checklist"]:
        md.append("- "+row["name"]+" — "+row["status"])
    md += ["", "## 已提供证据", ""]
    md += ["- "+e["name"]+" — "+e["status"]+" — 用户提供，尚未独立执行" for e in report["evidence"]]
    md += ["", "## 交付前核对", "", "- 明确功能范围与验收步骤。",
           "- 在独立环境运行适当测试，保留版本与输出。",
           "- 核对数据备份、部署、恢复和售后责任。",
           "- 不把私人配置、密钥或会话日志加入交付包。"]
    (output/"HANDOFF.md").write_text("\n".join(md)+"\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--evidence", type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Output already exists. Choose a new directory.")
    try:
        report = scan(args.project, args.output)
        add_evidence(report, args.evidence)
        write_report(report, args.output)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Cannot create report: {exc}\n")
    print(f"Created {args.output}. Findings: {len(report['findings'])}. Tests remain unverified.")
    return 1 if report["findings"] else 0


if __name__ == "__main__":
    sys.exit(main())

