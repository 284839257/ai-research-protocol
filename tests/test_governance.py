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

    def test_pending_proposal_does_not_need_approval(self):
        paths = ["proposals/pending/.gitkeep"]
        self.assertEqual([], MODULE.validate(paths, self.policy))

    def test_rule_change_without_approved_proposal_fails(self):
        errors = MODULE.validate(["protocol/00-core.md"], self.policy)
        self.assertTrue(any("已批准提案" in error for error in errors))

    def test_bootstrap_can_create_governance_without_prior_proposal(self):
        self.assertEqual([], MODULE.validate(["GOVERNANCE.md", "protocol/00-core.md"], self.policy, bootstrap=True))

    def test_unprotected_document_change_does_not_need_proposal(self):
        self.assertEqual([], MODULE.validate(["README.md"], self.policy))

    def test_protected_path_detection(self):
        self.assertTrue(MODULE.is_protected("protocol/03-evidence.md", self.policy["protected_paths"]))
        self.assertFalse(MODULE.is_protected("README.md", self.policy["protected_paths"]))


if __name__ == "__main__":
    unittest.main()
