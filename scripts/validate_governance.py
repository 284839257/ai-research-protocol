#!/usr/bin/env python3
"""检查规则变更是否具有合格且经过人工批准的提案。"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = ROOT / "governance" / "policy.json"


def load_policy() -> dict:
    return json.loads(POLICY_PATH.read_text(encoding="utf-8"))


def changed_files(base_ref: str) -> list[str]:
    result = subprocess.run(
        ["git", "diff", "--name-only", f"{base_ref}...HEAD"],
        cwd=ROOT,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        check=False,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "无法读取 Git 变更列表")
    return [line.strip().replace("\\", "/") for line in result.stdout.splitlines() if line.strip()]


def is_protected(path: str, protected_paths: list[str]) -> bool:
    return any(path == prefix or path.startswith(prefix.rstrip("/") + "/") for prefix in protected_paths)


def parse_fields(text: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line.startswith("- ") and "：" in line:
            key, value = line[2:].split("：", 1)
            fields[key.strip()] = value.strip()
    return fields


def validate_proposal(path: Path, policy: dict, require_approval: bool) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    fields = parse_fields(text)
    for field in policy["proposal_required_fields"]:
        if field not in fields:
            errors.append(f"{path.relative_to(ROOT)} 缺少字段：{field}")
    required_sections = [
        "## 要解决的问题",
        "## 证据",
        "## 适用范围",
        "## 反例与失效条件",
        "## 潜在冲突",
        "## 风险与回滚方案",
        "## 对应回归案例",
    ]
    for section in required_sections:
        if section not in text:
            errors.append(f"{path.relative_to(ROOT)} 缺少章节：{section}")
    if require_approval:
        if fields.get("状态") != policy["approved_status"]:
            errors.append(f"{path.relative_to(ROOT)} 状态必须为“{policy['approved_status']}”")
        if fields.get("用户最终批准") != policy["approval_value"]:
            errors.append(f"{path.relative_to(ROOT)} 缺少用户最终批准")
        if fields.get("批准人") != policy["owner"]:
            errors.append(f"{path.relative_to(ROOT)} 批准人必须是仓库所有者 {policy['owner']}")
    return errors


def base_has_governance(base_ref: str) -> bool:
    result = subprocess.run(
        ["git", "cat-file", "-e", f"{base_ref}:GOVERNANCE.md"],
        cwd=ROOT,
        capture_output=True,
        check=False,
    )
    return result.returncode == 0


def validate(paths: list[str], policy: dict, bootstrap: bool = False) -> list[str]:
    errors: list[str] = []
    rule_changes = [p for p in paths if is_protected(p, policy["protected_paths"])]
    approved = [p for p in paths if p.startswith("proposals/approved/") and p.endswith(".md")]
    pending_only = bool(paths) and all(p.startswith("proposals/pending/") or p.startswith("proposals/README.md") for p in paths)

    if rule_changes and not pending_only and not approved and not bootstrap:
        errors.append("修改正式规则时，必须在同一变更中加入 proposals/approved/ 下的已批准提案")

    for rel in approved:
        errors.extend(validate_proposal(ROOT / rel, policy, require_approval=True))

    for rel in paths:
        if rel.startswith("proposals/pending/") and rel.endswith(".md"):
            errors.extend(validate_proposal(ROOT / rel, policy, require_approval=False))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-ref", help="用于计算变更的 Git 基准引用")
    parser.add_argument("--changed-file", action="append", default=[], help="测试时直接传入变更路径")
    args = parser.parse_args()
    policy = load_policy()
    base_ref = args.base_ref or "HEAD~1"
    paths = args.changed_file or changed_files(base_ref)
    bootstrap = bool(args.base_ref and not base_has_governance(base_ref))
    errors = validate(paths, policy, bootstrap=bootstrap)
    if errors:
        print("规则治理检查失败：")
        for error in errors:
            print(f"- {error}")
        return 1
    mode = "（首次建立治理制度）" if bootstrap else ""
    print(f"规则治理检查通过{mode}，共检查 {len(paths)} 个变更文件。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
