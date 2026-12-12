"""ACC-3 verifies actual GitHub Actions results across risk levels."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_receipts import Fixture, SOURCE, CANDIDATE
import receipts as rv


def native():
    f = Fixture()
    f.manifest["acceptance"]["assurance"] = "risk-based"
    f.item.update(risk="medium", evidence=["ci"], assertions={"ci": ["repository::required"]})
    f.seal()
    return f


class RiskBasedAcceptance(unittest.TestCase):
    def test_ACC3_positive_native_required_ci(self):
        f = native()
        f.fail_paths.add("contents/" + rv.RECEIPT_POLICY)
        result = f.report()
        self.assertEqual(result["problems"], [])
        self.assertEqual(result["verified"], ["AC-001"])
        self.assertFalse(any(rv.RECEIPT_POLICY in p for p in f.calls))

    def test_ACC3_negative_failed_unrelated_or_wrong_source_ci(self):
        for edit in (
            lambda f: f.objects["actions/runs/99"].update(conclusion="failure"),
            lambda f: f.objects["actions/runs/99"].update(head_sha="f" * 40),
            lambda f: f.objects["actions/runs/99"].update(path=".github/workflows/not-ci.yml"),
            lambda f: setattr(f, "body", f.body.replace(SOURCE, "f" * 40)),
        ):
            with self.subTest(edit=edit):
                f = native()
                edit(f)
                self.assertTrue(f.report()["problems"])

    def test_ACC3_negative_source_tree_changed_without_reviewed_paths(self):
        f = native()
        f.candidate = CANDIDATE
        result = f.report()
        self.assertTrue(result["problems"])
        self.assertTrue(any("native source invalid" in p for p in result["problems"]))

    def test_ACC3_negative_unmapped_specialist_assertions_fail(self):
        for ev, assertions in (
            (["ci", "test"], {"ci": ["repository::required"], "test": ["domain::deny"]}),
            (["ci"], {"ci": ["business::assertion"]}),
            (["ci", "ui"], {"ci": ["repository::required"], "ui": ["render::reviewed"]}),
        ):
            with self.subTest(evidence=ev):
                f = native()
                f.item.update(evidence=ev, assertions=assertions)
                f.policy["producers"] = {}
                f.seal()
                self.assertTrue(f.report()["problems"])

    def test_ACC3_positive_critical_uses_real_steps_for_all_profiles(self):
        for profile in (None, "risk-based", "attested"):
            for risk in ("high", "critical"):
                with self.subTest(profile=profile, risk=risk):
                    f = native()
                    if profile is None:
                        f.manifest["acceptance"].pop("assurance")
                    else:
                        f.manifest["acceptance"]["assurance"] = profile
                    f.item.update(risk=risk, evidence=["ci", "test"],
                                  assertions={"ci": ["repository::required"], "test": ["step::Integration"]})
                    f.seal()
                    f.body = f.body.split("Acceptance-CI-Receipt:")[0]
                    self.assertEqual(f.report(), {"verified": ["AC-001"], "deferred": [], "problems": []})
                    self.assertFalse(any(rv.RECEIPT_POLICY in path or "/check-runs/" in path for path in f.calls))

    def test_ACC3_positive_multi_job_step_on_same_attempt(self):
        f = native()
        f.item.update(risk="high", evidence=["ci", "test"],
                      assertions={"ci": ["repository::required"], "test": ["step::Integration"]})
        f.seal()
        checks = f.objects["actions/runs/99/attempts/1/jobs?per_page=100&page=1"]
        suite = {**f.job, "id": 101, "name": "integration"}
        checks["jobs"].append(suite)
        f.job["steps"] = []
        self.assertEqual(f.report()["problems"], [])
        suite["head_sha"] = CANDIDATE
        self.assertTrue(f.report()["problems"])

    def test_ACC3_negative_missing_test_or_invalid_attempt_step(self):
        f = native()
        f.item["risk"] = "critical"
        self.assertIn("requires test evidence", ";".join(f.report()["problems"]))
        for update in ({"steps": []}, {"run_attempt": 2}, {"conclusion": "skipped"},
                       {"head_sha": CANDIDATE}, {"run_id": 77},
                       {"steps": [{"name": "Integration", "status": "completed", "conclusion": "skipped"}]},
                       {"steps": [{"name": "Integration", "status": "completed", "conclusion": "success"}] * 2}):
            with self.subTest(update=update):
                f = native()
                f.item.update(risk="high", evidence=["ci", "test"],
                              assertions={"ci": ["repository::required"], "test": ["step::Integration"]})
                f.seal()
                f.job.update(update)
                self.assertTrue(f.report()["problems"])

    def test_ACC3_positive_deferred_scope_uses_owner_issue(self):
        f = native()
        f.item.update(deferredTo="v1.1.0", deferIssue=13)
        f.seal()
        self.assertEqual(f.report(), {"verified": [], "deferred": ["AC-001"], "problems": []})
        self.assertFalse(any(rv.RECEIPT_POLICY in path for path in f.calls))

    def test_ACC3_negative_owner_marker_is_not_an_authenticated_decision(self):
        f = native()
        f.body = f.body.replace("Accepted-By: @owner", "Accepted-By: @other")
        self.assertTrue(f.report()["problems"])
