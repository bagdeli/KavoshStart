import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


class StackSelection(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.manifest = json.loads((ROOT / "intake/kavosh.project.example.json").read_text(encoding="utf-8"))
        self.manifest["kavoshStart"] = "v10.0.0"
        self.path = self.root / "docs/decisions/stack-exception.json"

    def invoke(self, *args):
        (self.root / "kavosh.project.json").write_text(json.dumps(self.manifest))
        return subprocess.run([sys.executable, str(ROOT / "scripts/scaffold.py"), str(self.root), *args],
                              capture_output=True, encoding="utf-8")

    def test_dotnet_first_and_auxiliary_language(self):
        result = self.invoke("--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_new_sqlserver_needs_owner_choice_before_writes_but_adoption_preserves_installation(self):
        stack = self.manifest["stack"]
        self.assertEqual(stack["database"], "sqlserver")
        stack.pop("sqlServer")
        for args in ((), ("--dry-run",)):
            result = self.invoke(*args)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("SRC-8 C4", result.stderr)
            self.assertEqual([p.name for p in self.root.iterdir()], ["kavosh.project.json"])
        result = self.invoke("--adopt")
        self.assertEqual(result.returncode, 0, result.stderr)
        preserved = json.loads((self.root / "kavosh.project.json").read_text())
        self.assertEqual(preserved["stack"], stack)
        self.assertNotIn("stack.sqlServer", (self.root / "PROJECT.md").read_text(encoding="utf-8"))

    def test_database_selection_is_independent_of_primary_framework_and_tier(self):
        stack = self.manifest["stack"]
        for edition in ("Express", "Standard", "Enterprise"):
            with self.subTest(edition=edition):
                stack["sqlServer"] = {"edition": edition, "version": "2022"}
                result = self.invoke("--dry-run")
                self.assertEqual(result.returncode, 0, result.stderr)
        del stack["sqlServer"]
        for database in ("postgresql", "sqlite", "mysql", "none"):
            with self.subTest(database=database):
                stack["database"] = database
                result = self.invoke("--dry-run")
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_supported_platform_and_missing_or_secondary_framework(self):
        for language, frameworks, accepted in (
            ("csharp", ["dotnet"], True), ("F#", [".NET"], True), ("vb.net", ["dotnet"], True),
            ("csharp", [], False), ("csharp", ["other", "dotnet"], False),
            ("typescript", [], False), (" ", ["dotnet"], False),
        ):
            with self.subTest(language=language, frameworks=frameworks):
                self.manifest["stack"].update(languages=[language], frameworks=frameworks)
                result = self.invoke("--dry-run")
                self.assertEqual(result.returncode == 0, accepted, result.stderr)
                if not accepted:
                    self.assertIn("SRC-8", result.stderr)

    def test_required_before_writing_and_bound_to_target(self):
        stack = self.manifest["stack"]
        stack.update(languages=["python", "csharp"], frameworks=["fastapi", "dotnet"])
        self.assertIn("SRC-8", self.invoke().stderr)
        self.assertFalse((self.root / "AGENTS.md").exists())
        self.assertEqual(self.invoke("--adopt", "--dry-run").returncode, 0)
        self.path.parent.mkdir(parents=True)
        record = dict(repo=self.manifest["repo"], languages=stack["languages"], frameworks=stack["frameworks"],
                      reason="Runtime required by host", approvedBy="Example manager", evidence="Decision 123")
        for field, invalid in (("approvedBy", " "), ("evidence", "<reference>"), ("reason", "TBD"),
                               ("languages", ["python"]), ("frameworks", []), ("repo", "other/project")):
            with self.subTest(field=field):
                self.path.write_text(json.dumps({**record, field: invalid}))
                self.assertIn("SRC-8", self.invoke("--dry-run").stderr)
        self.path.write_text(json.dumps(record))
        self.assertEqual(self.invoke("--dry-run").returncode, 0)
        self.assertEqual(self.invoke().returncode, 0)
        self.assertEqual(json.loads(self.path.read_text()), record)
        self.assertTrue((self.root / "PROJECT.md").is_file())
