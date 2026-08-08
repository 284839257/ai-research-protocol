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

    def test_git_change_without_authorization_record_fails(self):
        errors = MODULE.validate(["README.md"], self.policy)
        self.assertTrue(any("没有新增" in error for error in errors))

    def test_no_change_passes(self):
        self.assertEqual([], MODULE.validate([], self.policy))

    def valid_record(self) -> str:
        return """# Git 修改授权记录

- 授权编号：AUTH-TEST-01
- 状态：已明确确认
- 确认人：284839257
- 确认日期：2026-08-08
- 确认来源：测试对话
- 确认原文：确认按此方案更新 Git
- 授权目标：测试授权机制
- 授权范围：README 和测试
- 允许操作：修改、测试、提交和推送
- 超范围处理：停止并重新确认

## 讨论结论
测试。
## 计划修改区域
测试。
## 主要风险
测试。
## 验证计划
测试。
## 回滚方式
测试。
"""

    def validate_temp_record(self, text: str):
        with tempfile.NamedTemporaryFile("w", suffix=".md", dir=ROOT / "tests", encoding="utf-8", delete=False) as handle:
            handle.write(text)
            path = Path(handle.name)
        try:
            return MODULE.validate_authorization(path, self.policy)
        finally:
            path.unlink(missing_ok=True)

    def test_valid_explicit_confirmation_passes(self):
        self.assertEqual([], self.validate_temp_record(self.valid_record()))

    def test_ambiguous_status_fails(self):
        text = self.valid_record().replace("状态：已明确确认", "状态：大概同意")
        errors = self.validate_temp_record(text)
        self.assertTrue(any("状态必须" in error for error in errors))

    def test_wrong_confirmer_fails(self):
        text = self.valid_record().replace("确认人：284839257", "确认人：model-a")
        errors = self.validate_temp_record(text)
        self.assertTrue(any("确认人必须" in error for error in errors))

    def test_scope_expansion_rule_is_required(self):
        text = self.valid_record().replace("超范围处理：停止并重新确认", "超范围处理：模型自行决定")
        errors = self.validate_temp_record(text)
        self.assertTrue(any("停止并重新确认" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
