#!/usr/bin/env python3
"""检查 Git 变更是否包含结构完整的用户确认记录。"""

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
        ["git", "diff", "--name-only", f"{base_ref}...HEAD"], cwd=ROOT,
        text=True, encoding="utf-8", errors="replace", capture_output=True, check=False,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "无法读取 Git 变更列表")
    return [line.strip().replace("\\", "/") for line in result.stdout.splitlines() if line.strip()]


def parse_fields(text: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line.startswith("- ") and "：" in line:
            key, value = line[2:].split("：", 1)
            fields[key.strip()] = value.strip()
    return fields


def validate_authorization(path: Path, policy: dict) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    fields = parse_fields(text)
    for field in policy["required_fields"]:
        if not fields.get(field):
            errors.append(f"{path.relative_to(ROOT)} 缺少或未填写字段：{field}")
    for section in policy["required_sections"]:
        if section not in text:
            errors.append(f"{path.relative_to(ROOT)} 缺少章节：{section}")
    if fields.get("状态") != policy["confirmed_status"]:
        errors.append(f"{path.relative_to(ROOT)} 状态必须为“{policy['confirmed_status']}”")
    if fields.get("确认人") != policy["owner"]:
        errors.append(f"{path.relative_to(ROOT)} 确认人必须是仓库所有者 {policy['owner']}")
    if fields.get("超范围处理") != policy["out_of_scope_action"]:
        errors.append(f"{path.relative_to(ROOT)} 超出范围时必须停止并重新确认")
    return errors


def validate(paths: list[str], policy: dict) -> list[str]:
    if not paths:
        return []
    directory = policy["authorization_directory"]
    records = [path for path in paths if path.startswith(directory) and path.endswith(".md")]
    content_changes = [path for path in paths if not path.startswith(directory)]
    errors: list[str] = []
    if content_changes and not records:
        errors.append("Git 内容发生变化，但本次变更没有新增 authorizations/approved/ 授权记录")
    for rel in records:
        path = ROOT / rel
        if not path.exists():
            errors.append(f"授权记录不存在：{rel}")
        else:
            errors.extend(validate_authorization(path, policy))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-ref", help="用于计算变更的 Git 基准引用")
    parser.add_argument("--changed-file", action="append", default=[], help="测试时直接传入变更路径")
    args = parser.parse_args()
    policy = load_policy()
    paths = args.changed_file or changed_files(args.base_ref or "HEAD~1")
    errors = validate(paths, policy)
    if errors:
        print("Git 修改授权检查失败：")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"Git 修改授权检查通过，共检查 {len(paths)} 个变更文件。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
