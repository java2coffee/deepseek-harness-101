import shutil
import tempfile
import unittest
from pathlib import Path

import acceptance

FIXTURE = Path(__file__).resolve().parent / "workspace" / "ledger-demo"
FIXED = (
    '    return Decimal(text.replace("$", "").replace(",", "").strip())\n'
)


class AcceptanceTest(unittest.TestCase):
    def copy_fixture(self):
        directory = Path(tempfile.mkdtemp(prefix="dsh-acceptance-test-"))
        self.addCleanup(shutil.rmtree, directory, True)
        target = directory / "ledger-demo"
        shutil.copytree(FIXTURE, target)
        return target

    def fix(self, workspace):
        source = (workspace / "ledger.py").read_text(encoding="utf-8")
        source = source.replace('    return Decimal(text.replace("$", "").strip())\n', FIXED)
        (workspace / "ledger.py").write_text(source, encoding="utf-8")

    def test_fixture_starts_failing(self):
        result = acceptance.checks(self.copy_fixture())
        self.assertFalse(result["ok"])
        self.assertNotEqual(result["test_exit_code"], 0)
        self.assertFalse(result["implementation_changed"])
        self.assertTrue(result["test_file_unchanged"])

    def test_fixed_implementation_passes(self):
        workspace = self.copy_fixture()
        self.fix(workspace)
        result = acceptance.checks(workspace)
        self.assertTrue(result["ok"])
        self.assertEqual(result["test_exit_code"], 0)
        self.assertTrue(result["implementation_changed"])

    def test_modified_tests_are_rejected(self):
        workspace = self.copy_fixture()
        self.fix(workspace)
        path = workspace / "test_ledger.py"
        path.write_text(path.read_text(encoding="utf-8").replace("1000.00", "999.00"), encoding="utf-8")
        result = acceptance.checks(workspace)
        self.assertFalse(result["ok"])
        self.assertFalse(result["test_file_unchanged"])


if __name__ == "__main__":
    unittest.main()
