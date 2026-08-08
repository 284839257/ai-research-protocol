import importlib.util
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("validate_governance", ROOT / "scripts" / "validate_governance.py")
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(MODULE)


class GovernanceTests(unittest.TestCase):
    def setUp(self):
        self.policy = MODULE.load_policy()

    def test_path_tiers(self):
        self.assertEqual("G0", MODULE.tier_for_path("GOVERNANCE.md", self.policy))
        self.assertEqual("G0", MODULE.tier_for_path("scripts/validate_governance.py", self.policy))
        self.assertEqual("G1", MODULE.tier_for_path("protocol/03-evidence.md", self.policy))
        self.assertEqual("G2", MODULE.tier_for_path("memory/error-ledger.md", self.policy))
        self.assertIsNone(MODULE.tier_for_path("README.md", self.policy))

    def test_highest_tier_wins(self):
        paths = ["memory/error-ledger.md", "protocol/03-evidence.md", "GOVERNANCE.md"]
        self.assertEqual("G0", MODULE.highest_tier(paths, self.policy))

    def test_rule_change_without_approved_proposal_fails(self):
        errors = MODULE.validate(["protocol/03-evidence.md"], self.policy)
        self.assertTrue(any("G1" in error and "提案" in error for error in errors))

    def test_bootstrap_can_create_governance_without_prior_proposal(self):
        self.assertEqual([], MODULE.validate(["GOVERNANCE.md", "protocol/00-core.md"], self.policy, bootstrap=True))

    def test_pending_proposal_does_not_need_human_approval(self):
        self.assertEqual([], MODULE.validate(["proposals/pending/.gitkeep"], self.policy))

    def test_unprotected_document_change_does_not_need_proposal(self):
        self.assertEqual([], MODULE.validate(["README.md"], self.policy))

    def test_g1_and_g2_do_not_require_human_by_default(self):
        self.assertFalse(self.policy["tiers"]["G1"]["human_required"])
        self.assertFalse(self.policy["tiers"]["G2"]["human_required"])
        self.assertTrue(self.policy["tiers"]["G0"]["human_required"])

    def proposal_text(self, tier: str, human_approval: str = "不适用", approver: str = "") -> str:
        method = self.policy["tiers"][tier]["approval_method"]
        reviews = self.policy["tiers"][tier]["min_independent_reviews"]
        return f"""# 规则变更提案

- 提案编号：PROP-TEST-01
- 状态：已批准
- 提案人类型：AI
- 提案人或模型：proposer-a
- 目标规则等级：{tier}
- 审批方式：{method}
- 独立审查数量：{reviews}
- 独立审查结论：通过
- 自动检查：通过
- 是否存在未解决异议：否
- 是否触发人工升级：否
- 用户最终批准：{human_approval}
- 批准人：{approver}

## 要解决的问题
测试。
## 证据
测试。
## 适用范围
测试。
## 反例与失效条件
测试。
## 潜在冲突
测试。
## 风险与回滚方案
测试。
## 对应回归案例
测试。
## 独立审查记录
测试。
"""

    def validate_temp_proposal(self, text: str, expected_tier: str):
        with tempfile.NamedTemporaryFile("w", suffix=".md", dir=ROOT / "tests", encoding="utf-8", delete=False) as handle:
            handle.write(text)
            path = Path(handle.name)
        try:
            return MODULE.validate_proposal(path, self.policy, expected_tier, require_approval=True)
        finally:
            path.unlink(missing_ok=True)

    def test_g1_passes_without_human_approval_after_two_reviews(self):
        self.assertEqual([], self.validate_temp_proposal(self.proposal_text("G1"), "G1"))

    def test_g0_still_requires_human_direction(self):
        errors = self.validate_temp_proposal(self.proposal_text("G0"), "G0")
        self.assertTrue(any("用户最终批准" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
