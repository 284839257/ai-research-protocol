#!/usr/bin/env python3
"""按风险等级检查规则提案和放行门槛。"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = ROOT / "governance" / "policy.json"
TIER_ORDER = {"G2": 0, "G1": 1, "G0": 2}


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


def path_matches(path: str, prefix: str) -> bool:
    return path == prefix or path.startswith(prefix.rstrip("/") + "/")


def tier_for_path(path: str, policy: dict) -> str | None:
    for tier in ("G0", "G1", "G2"):
        if any(path_matches(path, prefix) for prefix in policy["path_tiers"][tier]):
            return tier
    return None


def highest_tier(paths: list[str], policy: dict) -> str | None:
    tiers = [tier_for_path(path, policy) for path in paths]
    present = [tier for tier in tiers if tier]
    return max(present, key=TIER_ORDER.get) if present else None


def parse_fields(text: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line.startswith("- ") and "：" in line:
            key, value = line[2:].split("：", 1)
            fields[key.strip()] = value.strip()
    return fields


def validate_proposal(path: Path, policy: dict, expected_tier: str | None, require_approval: bool) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    fields = parse_fields(text)
    for field in policy["proposal_required_fields"]:
        if field not in fields:
            errors.append(f"{path.relative_to(ROOT)} 缺少字段：{field}")
    for section in (
        "## 要解决的问题", "## 证据", "## 适用范围", "## 反例与失效条件",
        "## 潜在冲突", "## 风险与回滚方案", "## 对应回归案例", "## 独立审查记录",
    ):
        if section not in text:
            errors.append(f"{path.relative_to(ROOT)} 缺少章节：{section}")
    if not require_approval:
        return errors

    tier = fields.get("目标规则等级")
    if tier not in policy["tiers"]:
        errors.append(f"{path.relative_to(ROOT)} 目标规则等级无效")
        return errors
    if expected_tier and TIER_ORDER[tier] < TIER_ORDER[expected_tier]:
        errors.append(f"{path.relative_to(ROOT)} 规则等级不能低于实际变更等级 {expected_tier}")
    gate = policy["tiers"][tier]
    if fields.get("状态") != policy["approved_status"]:
        errors.append(f"{path.relative_to(ROOT)} 状态必须为“{policy['approved_status']}”")
    if fields.get("审批方式") != gate["approval_method"]:
        errors.append(f"{path.relative_to(ROOT)} {tier} 审批方式必须为“{gate['approval_method']}”")
    try:
        review_count = int(fields.get("独立审查数量", "0"))
    except ValueError:
        review_count = -1
    if review_count < gate["min_independent_reviews"]:
        errors.append(f"{path.relative_to(ROOT)} 至少需要 {gate['min_independent_reviews']} 个独立审查")
    if fields.get("独立审查结论") != policy["pass_value"]:
        errors.append(f"{path.relative_to(ROOT)} 独立审查尚未一致通过")
    if fields.get("自动检查") != policy["pass_value"]:
        errors.append(f"{path.relative_to(ROOT)} 自动检查尚未通过")
    if fields.get("是否存在未解决异议") != policy["no_value"]:
        errors.append(f"{path.relative_to(ROOT)} 仍有未解决异议")

    escalated = fields.get("是否触发人工升级") == policy["yes_value"]
    if gate["human_required"] or escalated:
        if fields.get("用户最终批准") != policy["yes_value"]:
            errors.append(f"{path.relative_to(ROOT)} 此变更需要用户最终批准")
        if fields.get("批准人") != policy["owner"]:
            errors.append(f"{path.relative_to(ROOT)} 批准人必须是仓库所有者 {policy['owner']}")
    return errors


def base_has_governance(base_ref: str) -> bool:
    result = subprocess.run(
        ["git", "cat-file", "-e", f"{base_ref}:GOVERNANCE.md"], cwd=ROOT,
        capture_output=True, check=False,
    )
    return result.returncode == 0


def validate(paths: list[str], policy: dict, bootstrap: bool = False) -> list[str]:
    errors: list[str] = []
    rule_tier = highest_tier(paths, policy)
    approved = [p for p in paths if p.startswith("proposals/approved/") and p.endswith(".md")]
    pending_only = bool(paths) and all(
        p.startswith("proposals/pending/") or p == "proposals/README.md" for p in paths
    )
    if rule_tier and not pending_only and not approved and not bootstrap:
        errors.append(f"修改 {rule_tier} 正式规则时，必须加入 proposals/approved/ 下达到对应门槛的提案")
    for rel in approved:
        errors.extend(validate_proposal(ROOT / rel, policy, rule_tier, require_approval=True))
    for rel in paths:
        if rel.startswith("proposals/pending/") and rel.endswith(".md"):
            errors.extend(validate_proposal(ROOT / rel, policy, None, require_approval=False))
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
