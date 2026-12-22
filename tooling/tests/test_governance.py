"""Offline tests for layer P checks added in #6 (tooling/src/governance.py)."""
import os
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import governance as g  # noqa: E402

SHA = "11bd71901bbe5b1630ceea73d27597364c9af683"
M = {"repo": "bagdeli/Example", "kavoshStart": "v1.1.0"}
KAVOSH_OK = """jobs:
  kavosh:
    uses: bagdeli/KavoshStart/.github/workflows/kavosh-governance.yml@v1.1.0
    with:
      enforce: true
  main-guard:
    uses: bagdeli/KavoshStart/.github/workflows/kavosh-main-guard.yml@v1.1.0
  health:
    uses: bagdeli/KavoshStart/.github/workflows/kavosh-health.yml@v1.1.0
"""
CI_OK = "jobs:\n  required:\n    runs-on: ubuntu-latest\n"
REL_OK = "jobs:\n  release:\n    uses: bagdeli/KavoshStart/.github/workflows/kavosh-release.yml@v1.1.0\n"


def wf(kavosh=KAVOSH_OK, ci=CI_OK, rel=REL_OK):
    out = {".github/workflows/ci.yml": ci, ".github/workflows/release.yml": rel}
    if kavosh is not None:
        out[".github/workflows/kavosh.yml"] = kavosh
    return out


def fails(results):
    return [r for r in results if r[0] == "fail"]


class Pinning(unittest.TestCase):
    def test_SEC2_positive_sha_pins_and_exact_kavosh_tag(self):
        """Covers: REL-6 (positive)"""
        text = f"steps:\n  - uses: actions/checkout@{SHA} # v4.2.2\n" + KAVOSH_OK
        self.assertEqual(g.unpinned_uses({"a.yml": text}, M), [])

    def test_SEC2_positive_local_action(self):
        self.assertEqual(g.unpinned_uses({"a.yml": "  - uses: ./.github/actions/x\n"}, M), [])

    def test_SEC2_negative_mutable_docker_action(self):
        self.assertEqual(len(g.unpinned_uses({"a.yml": "  - uses: docker://alpine:3\n"}, M)), 1)

    def test_SEC2_positive_docker_action_digest(self):
        self.assertEqual(g.unpinned_uses({"a.yml": f"  - uses: docker://alpine@sha256:{'a' * 64}\n"}, M), [])

    def test_SEC2_negative_tag_or_branch_pin(self):
        for ref in ("actions/checkout@v4", "actions/checkout@main", "actions/checkout"):
            self.assertEqual(len(g.unpinned_uses({"a.yml": f"      - uses: {ref}\n"}, M)), 1, ref)

    def test_REL6_negative_floating_or_mismatched_kavosh_ref(self):
        for ver in ("v1", "main", "v1.0.0"):
            text = f"    uses: bagdeli/KavoshStart/.github/workflows/kavosh-health.yml@{ver}\n"
            self.assertEqual(len(g.unpinned_uses({"k.yml": text}, M)), 1, ver)


class Wiring(unittest.TestCase):
    def test_AI4_positive_wired(self):
        """Covers: CI-7, REL-4, REL-5 (positive)"""
        self.assertEqual(fails(g.wiring_problems(wf(), M)), [])

    def test_AI4_negative_kavosh_yml_deleted(self):
        self.assertEqual(len(fails(g.wiring_problems(wf(kavosh=None), M))), 1)

    def test_AI4_negative_guard_job_removed(self):
        text = KAVOSH_OK.replace("kavosh-main-guard.yml", "something-else.yml")
        self.assertTrue(any("kavosh-main-guard" in r[2] for r in fails(g.wiring_problems(wf(kavosh=text), M))))

    def test_AI4_negative_enforce_false_outside_adoption(self):
        text = KAVOSH_OK.replace("enforce: true", "enforce: false")
        self.assertEqual(len(fails(g.wiring_problems(wf(kavosh=text), M))), 1)
        self.assertEqual(len(fails(g.wiring_problems(wf(kavosh=text), dict(M, adoptionPhase=True)))), 1)

    def test_AI4_negative_consumer_cannot_spoof_kavoshstart_identity(self):
        own_workflows = wf(
            kavosh=KAVOSH_OK.replace("bagdeli/KavoshStart/.github/workflows/", "./.github/workflows/").replace("@v1.1.0", ""),
            rel=REL_OK.replace("bagdeli/KavoshStart/.github/workflows/", "./.github/workflows/").replace("@v1.1.0", ""))
        findings = fails(g.wiring_problems(own_workflows, M, actual_repo="bagdeli/Demo"))
        self.assertTrue(any("expected uses: bagdeli/KavoshStart" in r[3] for r in findings))

    def test_CI7_negative_no_required_job(self):
        self.assertTrue(any(r[1] == "CI-7" for r in fails(g.wiring_problems(wf(ci="jobs:\n  test:\n"), M))))

    def test_REL5_negative_ungated_release(self):
        """Covers: REL-4 (negative)"""
        rel = "jobs:\n  r:\n    steps:\n      - uses: googleapis/release-please-action@x\n"
        self.assertTrue(any(r[1] == "REL-5" for r in fails(g.wiring_problems(wf(rel=rel), M))))

    def test_AI4_positive_kavoshstart_uses_local_refs(self):
        own = {"repo": "bagdeli/KavoshStart", "kavoshStart": "self"}
        text = KAVOSH_OK.replace("bagdeli/KavoshStart/.github/workflows/", "./.github/workflows/").replace("@v1.1.0", "")
        rel = REL_OK.replace("bagdeli/KavoshStart/.github/workflows/", "./.github/workflows/").replace("@v1.1.0", "")
        self.assertEqual(fails(g.wiring_problems(wf(kavosh=text, rel=rel), own)), [])


class AdapterWiring(unittest.TestCase):
    def test_CI7_REL5_positive_declared_nondefault_workflows(self):
        manifest = dict(M)
        manifest["ci"] = {"requiredWorkflow": ".github/workflows/foundation-conformance.yml"}
        manifest["release"] = {
            "strategy": "changesets",
            "workflow": ".github/workflows/publish-foundation-release.yml",
        }
        workflows = {
            ".github/workflows/kavosh.yml": KAVOSH_OK,
            ".github/workflows/foundation-conformance.yml": "jobs:\n  required:\n    runs-on: ubuntu-latest\n",
            ".github/workflows/publish-foundation-release.yml": "jobs:\n  publish:\n    runs-on: ubuntu-latest\n",
        }
        self.assertEqual(fails(g.wiring_problems(workflows, manifest)), [])

    def test_CI7_negative_declared_required_workflow_missing(self):
        manifest = dict(M)
        manifest["ci"] = {"requiredWorkflow": ".github/workflows/foundation-conformance.yml"}
        findings = fails(g.wiring_problems(wf(), manifest))
        self.assertTrue(any(r[1] == "CI-7" and "missing" in r[3] for r in findings))

    def test_REL4_positive_changesets_adapter_with_equivalent_adr(self):
        old = os.getcwd()
        with tempfile.TemporaryDirectory() as td:
            os.chdir(td)
            try:
                Path(".github/workflows").mkdir(parents=True)
                Path(".github/workflows/publish.yml").write_text("name: release\n", encoding="utf-8")
                Path(".changeset").mkdir()
                Path(".changeset/config.json").write_text("{}", encoding="utf-8")
                Path("docs/decisions").mkdir(parents=True)
                Path("docs/decisions/0001-release.md").write_text(
                    "# Release strategy\nSemVer vX.Y.Z immutable tag from exact source with provenance and release gate.\n",
                    encoding="utf-8",
                )
                m = {"release": {"strategy": "changesets",
                                 "workflow": ".github/workflows/publish.yml",
                                 "strategyADR": "docs/decisions/0001-release.md"}}
                self.assertEqual(fails(g.release_adapter_problems(m)), [])
            finally:
                os.chdir(old)

    def test_REL4_positive_default_make_release_artifact_adapter(self):
        m = {
            "deploy": {"method": "release-artifact"},
            "automation": {"interface": "make"},
            "release": {"strategy": "release-please"},
        }
        self.assertEqual(fails(g.release_adapter_problems(m)), [])

    def test_REL4_positive_explicit_non_make_release_artifact_adapter(self):
        m = {
            "deploy": {"method": "release-artifact"},
            "automation": {"interface": "package-scripts"},
            "release": {
                "strategy": "release-please",
                "artifact": {
                    "command": "corepack enable && pnpm install --frozen-lockfile && pnpm package",
                    "paths": ["dist/*.zip"],
                },
            },
        }
        self.assertEqual(fails(g.release_adapter_problems(m)), [])

    def test_REL4_negative_non_make_release_artifact_without_adapter(self):
        m = {
            "deploy": {"method": "release-artifact"},
            "automation": {"interface": "package-scripts"},
            "release": {"strategy": "release-please"},
        }
        findings = fails(g.release_adapter_problems(m))
        self.assertTrue(any(r[1] == "REL-4" and "release.artifact.command + paths" in r[3] for r in findings))

    def test_REL4_positive_non_artifact_deploy_does_not_require_packaging_adapter(self):
        m = {
            "deploy": {"method": "pull-build"},
            "automation": {"interface": "package-scripts"},
            "release": {"strategy": "release-please"},
        }
        self.assertEqual(fails(g.release_adapter_problems(m)), [])

    def test_REL4_negative_changesets_adapter_without_equivalent_adr(self):
        old = os.getcwd()
        with tempfile.TemporaryDirectory() as td:
            os.chdir(td)
            try:
                Path(".github/workflows").mkdir(parents=True)
                Path(".github/workflows/publish.yml").write_text("name: release\n", encoding="utf-8")
                Path(".changeset").mkdir()
                Path(".changeset/config.json").write_text("{}", encoding="utf-8")
                m = {"release": {"strategy": "changesets",
                                 "workflow": ".github/workflows/publish.yml"}}
                findings = fails(g.release_adapter_problems(m))
                self.assertTrue(any(r[1] == "REL-4" for r in findings))
                self.assertTrue(any(r[1] == "REL-3" for r in findings))
            finally:
                os.chdir(old)


class WorkflowTimeoutChecks(unittest.TestCase):
    def test_CI3_positive_reusable_caller_without_timeout(self):
        text = """on:
  workflow_call:
    inputs:
      runs-on:
        type: string
jobs:
  governance:
    uses: bagdeli/KavoshStart/.github/workflows/kavosh-governance.yml@v1.2.0
    with:
      runs-on: ${{ inputs.runs-on }}
"""
        self.assertEqual(g.jobs_without_timeout(text), [])

    def test_CI3_positive_local_job_with_timeout(self):
        text = """jobs:
  required:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - run: true
"""
        self.assertEqual(g.jobs_without_timeout(text), [])

    def test_CI3_negative_local_job_without_timeout(self):
        text = """jobs:
  required:
    runs-on: ubuntu-latest
    steps:
      - run: true
"""
        self.assertEqual(g.jobs_without_timeout(text), ["required"])

    def test_CI3_negative_mixed_only_flags_unbounded_local_job(self):
        text = """jobs:
  reusable:
    uses: bagdeli/KavoshStart/.github/workflows/kavosh-health.yml@v1.2.0
    with:
      runs-on: '["self-hosted","linux","x64","demo"]'
  bounded:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - run: true
  unbounded:
    runs-on: ubuntu-latest
    steps:
      - run: true
"""
        self.assertEqual(g.jobs_without_timeout(text), ["unbounded"])


TEMPLATE_BODY = """Closes #1

## AI involvement
<!-- Agent and model, or "none". -->
- Agent / model:
- Human reviewed the full diff: [ ]

Co-Authored-By: <Agent> <noreply@example.com>

## Checklist
"""


class AiSection(unittest.TestCase):
    def body(self, agent, trailer=None):
        b = TEMPLATE_BODY.replace("- Agent / model:", f"- Agent / model: {agent}")
        if trailer is not None:
            b = b.replace("Co-Authored-By: <Agent> <noreply@example.com>", trailer)
        return b

    def test_PR4_negative_untouched_template(self):
        self.assertTrue(fails(g.ai_section_problems(TEMPLATE_BODY)))

    def test_PR4_negative_missing_section(self):
        self.assertTrue(fails(g.ai_section_problems("Closes #1\n")))

    def test_AI3_positive_agent_with_real_trailer(self):
        b = self.body("Claude Code (Opus 5.5)", "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>")
        self.assertEqual(fails(g.ai_section_problems(b)), [])

    def test_AI3_negative_agent_with_placeholder_trailer(self):
        self.assertTrue(fails(g.ai_section_problems(self.body("Codex"))))

    def test_AI3_negative_agent_without_trailer(self):
        self.assertTrue(fails(g.ai_section_problems(self.body("Codex", ""))))

    def test_PR4_positive_none_without_trailer(self):
        self.assertEqual(fails(g.ai_section_problems(self.body("none", ""))), [])

    def test_AI3_negative_none_but_placeholder_left(self):
        self.assertTrue(fails(g.ai_section_problems(self.body("none"))))


class StandardPinIdentity(unittest.TestCase):
    def test_STD1_positive_consumer_exact_release_pin(self):
        """Covers: STD-1 (positive)"""
        self.assertEqual(fails(g.standard_pin_problems(
            {"repo": "bagdeli/ExampleConsumer", "kavoshStart": "v1.7.0"}, "bagdeli/ExampleConsumer")), [])

    def test_STD1_positive_canonical_standard_uses_self(self):
        self.assertEqual(fails(g.standard_pin_problems(
            {"repo": "bagdeli/KavoshStart", "kavoshStart": "self"}, "bagdeli/KavoshStart")), [])

    def test_STD1_negative_consumer_cannot_use_self(self):
        """Covers: STD-1 (negative)"""
        out = fails(g.standard_pin_problems(
            {"repo": "bagdeli/ExampleConsumer", "kavoshStart": "self"}, "bagdeli/ExampleConsumer"))
        self.assertTrue(any(r[1] == "STD-1" for r in out))

    def test_STD1_negative_standard_cannot_pin_its_previous_release(self):
        out = fails(g.standard_pin_problems(
            {"repo": "bagdeli/KavoshStart", "kavoshStart": "v1.7.0"}, "bagdeli/KavoshStart"))
        self.assertTrue(any(r[1] == "STD-1" for r in out))


class StandardLifecycle(unittest.TestCase):
    def test_STD2_positive_normal_operation(self):
        """Covers: STD-2 (positive)"""
        out = g.standard_lifecycle_problems({"tier": "T1"})
        self.assertEqual(fails(out), [])

    def test_STD2_negative_legacy_adoption_true(self):
        """Covers: STD-2 (negative)"""
        out = g.standard_lifecycle_problems({"tier": "T1", "adoptionPhase": True})
        self.assertTrue(any(r[1] == "STD-2" for r in fails(out)))

    def test_ACC1_positive_T2_continuous_required_profile(self):
        out = g.standard_lifecycle_problems({"tier": "T2", "acceptance": {"mode": "continuous"}})
        self.assertEqual([r for r in fails(out) if r[1] == "ACC-1"], [])

    def test_ACC1_positive_T2_owner_led_without_continuous_profile(self):
        out = g.standard_lifecycle_problems({"tier": "T2", "acceptance": {"mode": "none"}})
        self.assertFalse(any(r[1] == "ACC-1" for r in fails(out)))
        self.assertTrue(any("owner-operated" in r[3] for r in out))

    def test_ACC1_positive_continuous_with_scoped_tests(self):
        old = g.acceptance_scope
        g.acceptance_scope = lambda: {"schemaVersion": 1, "targetRelease": "v1.0.0", "items": [
            {"id": "AC-001", "issue": 12, "owner": "owner", "risk": "high", "evidence": ["ci", "test"],
             "assertions": {"ci": ["repository::required"], "test": ["step::Integration"]}}]}
        try:
            for tier in ("T1", "T2"):
                self.assertEqual(fails(g.acceptance_scope_problems(
                    {"tier": tier, "acceptance": {"mode": "continuous"}})), [])
        finally:
            g.acceptance_scope = old


class TestStagingManifestSchema(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((Path(__file__).resolve().parents[2] / "intake/kavosh.project.example.json").read_text(encoding="utf-8"))
        self.manifest["kavoshStart"] = "v1.2.3"
        self.manifest["runtime"] = "server"
        self.manifest["release"]["testStaging"] = {
            "schemaVersion": 1, "target": "test", "callerWorkflow": ".github/workflows/rc.yml",
            "prerequisites": {key: {"acceptanceId": "AC-001", "assertion": "backup::restore"}
                              for key in ("full", "originals", "recovery", "capacity")}}

    def test_manifest_schema_enforces_declared_unique_items_and_max_items(self):
        self.assertTrue(g.validate(["server", "server"], {
            "type": "array", "uniqueItems": True, "items": {"type": "string"}}))
        self.assertTrue(g.validate(["a", "b", "c"], {
            "type": "array", "maxItems": 2, "items": {"type": "string"}}))
        self.assertEqual(g.validate(["a", "b"], {
            "type": "array", "minItems": 1, "maxItems": 2, "uniqueItems": True,
            "items": {"type": "string"}}), [])

    def test_REL7_positive_staging_contract_schema(self):
        self.assertEqual(g.validate(self.manifest, g.SCHEMA), [])

    def test_REL7_negative_staging_contract_malformed_values_are_rejected(self):
        cases = [
            (lambda m: m["release"].update(testStaging=None), "expected object"),
            (lambda m: m["release"]["testStaging"].update(schemaVersion=True), "expected integer"),
            (lambda m: m["release"]["testStaging"].update(target="production"), "does not equal"),
            (lambda m: m["release"]["testStaging"].update(prerequisites=[]), "expected object"),
            (lambda m: m["release"]["testStaging"]["prerequisites"]["full"].pop("assertion"), "required"),
            (lambda m: m["release"]["testStaging"]["prerequisites"]["full"].update(extra=True), "unknown field"),
        ]
        for mutate, expected in cases:
            with self.subTest(expected=expected):
                candidate = copy.deepcopy(self.manifest)
                mutate(candidate)
                self.assertIn(expected, "; ".join(g.validate(candidate, g.SCHEMA)))


class ContinuousAcceptance(unittest.TestCase):
    def setUp(self):
        self.original = g.acceptance_scope
        g.acceptance_scope = lambda: {
            "schemaVersion": 1,
            "targetRelease": "v0.1.0",
            "items": [{"id": "AC-001", "issue": 12, "owner": "bagdeli", "risk": "high",
                       "evidence": ["ci", "test"]}],
        }
        self.manifest = {"acceptance": {"mode": "continuous", "assurance": "risk-based"}}

    def tearDown(self):
        g.acceptance_scope = self.original

    def test_ACC1_positive_valid_scope_and_pr_mapping(self):
        self.assertEqual(fails(g.acceptance_scope_problems(self.manifest)), [])
        body = "## Acceptance mapping\n- AC-001\n"
        self.assertEqual(fails(g.acceptance_mapping_problems(self.manifest, body)), [])

    def test_ACC1_negative_unknown_missing_and_false_status_fields(self):
        self.assertTrue(fails(g.acceptance_mapping_problems(self.manifest, "## Acceptance mapping\n- AC-999\n")))
        self.assertTrue(fails(g.acceptance_mapping_problems(self.manifest, "## What and why\nx\n")))
        g.acceptance_scope = lambda: {
            "schemaVersion": 1, "targetRelease": "v0.1.0",
            "items": [{"id": "AC-001", "issue": 12, "owner": "bagdeli", "risk": "high",
                       "evidence": ["ci"], "status": "accepted"}],
        }
        out = fails(g.acceptance_scope_problems(self.manifest))
        self.assertTrue(out)
        self.assertIn("live status", out[0][3])
        self.assertIn("requires test evidence", out[0][3])


class ArchitecturalDecision(unittest.TestCase):
    def test_DOC2_positive_breaking_control_plane_with_adr(self):
        """Covers: DOC-2 (positive)"""
        out = g.architectural_decision_problems(
            "feat(standard)!: change governance",
            [{"filename": "standard/RULES.md"},
             {"filename": "docs/decisions/0011-risk-evidence-delegated-merge.md"}],
        )
        self.assertEqual(fails(out), [])

    def test_DOC2_negative_breaking_control_plane_without_adr(self):
        """Covers: DOC-2 (negative)"""
        out = g.architectural_decision_problems(
            "feat(standard)!: change governance",
            [{"filename": "standard/RULES.md"}],
        )
        self.assertTrue(any(r[1] == "DOC-2" for r in fails(out)))


class CapabilityProfiles(unittest.TestCase):
    def test_database_schema_keeps_existing_choices_and_accepts_sqlserver(self):
        schema = g.SCHEMA["properties"]["stack"]
        stack = {"languages": ["csharp"]}
        self.assertEqual(g.validate(stack, schema), [])
        for db in ("sqlserver", "postgresql", "mysql", "sqlite", "none"):
            with self.subTest(database=db):
                self.assertEqual(g.validate(dict(stack, database=db), schema), [])
        for db in ("mssql", "sql-server", "SQLServer"):
            with self.subTest(database=db):
                self.assertTrue(g.validate(dict(stack, database=db), schema))

    def test_sqlserver_target_requires_matching_engine_edition_and_release_year(self):
        schema = g.SCHEMA["properties"]["stack"]
        stack = {"languages": ["csharp"], "database": "sqlserver"}
        target = {"edition": "Standard", "version": "2025"}
        for edition in ("Express", "Standard", "Enterprise"):
            for year in ("2022", "2025"):
                with self.subTest(edition=edition, year=year):
                    self.assertEqual(g.validate(dict(stack, sqlServer=dict(edition=edition, version=year)), schema), [])
        for bad in ({"edition": "Express"}, {"version": "2025"}, dict(target, edition="Developer"),
                    dict(target, edition="Evaluation"), dict(target, version="latest"),
                    dict(target, version="2025-preview"), dict(target, version=2025), dict(target, extra=True)):
            with self.subTest(profile=bad):
                self.assertTrue(g.validate(dict(stack, sqlServer=bad), schema))
        for engine in ({}, {"database": "postgresql"}, {"database": "none"}):
            with self.subTest(engine=engine):
                self.assertTrue(g.validate(dict(engine, languages=["csharp"], sqlServer=target), schema))

    def test_sqlserver_needs_both_database_capabilities(self):
        m = {"stack": {"database": "sqlserver"}, "capabilities": ["server", "persistent-data", "migration"]}
        self.assertEqual(fails(g.capability_profile_problems(m)), [])
        for missing in ("persistent-data", "migration"):
            with self.subTest(missing=missing):
                changed = dict(m, capabilities=[c for c in m["capabilities"] if c != missing])
                errors = fails(g.capability_profile_problems(changed))
                self.assertEqual([row[1] for row in errors], ["CAP-2"])
                self.assertIn(missing, errors[0][3])

    def test_CAP1_positive_nonempty_catalog_capabilities(self):
        out = g.capability_profile_problems({
            "capabilities": ["control-plane", "infrastructure"],
            "runtime": "none",
            "ui": {"kind": "none"},
            "stack": {"database": "none", "frameworks": []},
            "deploy": {"method": "none"},
            "data": {"sensitivity": "none", "regulatedIntegrations": []},
        })
        self.assertEqual(fails(out), [])

    def test_CAP1_negative_missing_duplicate_or_malformed_capabilities(self):
        cases = [
            {},
            {"capabilities": []},
            {"capabilities": ["server", "server"]},
            {"capabilities": ["server", {"name": "browser-ui"}]},
            {"capabilities": ["made-up-capability"]},
        ]
        for manifest in cases:
            with self.subTest(manifest=manifest):
                self.assertTrue(any(r[1] == "CAP-1" for r in fails(g.capability_profile_problems(manifest))))

    def test_CAP2_positive_derivable_capabilities_are_composable(self):
        m = {
            "capabilities": [
                "package", "server", "browser-ui", "persistent-data", "migration",
                "release-artifact", "regulated", "cms-wordpress", "infrastructure",
            ],
            "projectKind": "library",
            "runtime": "server",
            "ui": {"kind": "admin"},
            "stack": {"database": "postgresql", "frameworks": ["WordPress", "WooCommerce"]},
            "deploy": {"method": "release-artifact"},
            "data": {"sensitivity": "financial", "regulatedIntegrations": ["bank"]},
        }
        self.assertEqual(fails(g.capability_profile_problems(m)), [])

    def test_CAP2_negative_manifest_facts_cannot_hide_required_capabilities(self):
        m = {
            "capabilities": ["server"],
            "runtime": "server",
            "ui": {"kind": "web"},
            "stack": {"database": "mysql", "frameworks": ["wordpress"]},
            "deploy": {"method": "pull-build"},
            "data": {"sensitivity": "personal", "regulatedIntegrations": ["payment-provider"]},
        }
        out = fails(g.capability_profile_problems(m))
        cap2 = [r for r in out if r[1] == "CAP-2"]
        self.assertEqual(len(cap2), 1)
        for expected in ("browser-ui", "persistent-data", "migration", "regulated", "cms-wordpress"):
            self.assertIn(expected, cap2[0][3])


class ChangeRisk(unittest.TestCase):
    def test_CR1_positive_declared_risk_and_capabilities(self):
        """Covers: CR-1 (positive)"""
        out, risk = g.change_risk_problems(
            "## Change risk\nRisk: medium\nCapabilities: public-api, tests\nRationale: bounded behavior change\n",
            [{"filename": "src/api.py"}],
        )
        self.assertEqual(fails(out), [])
        self.assertEqual(risk, "medium")

    def test_CR1_negative_missing_declaration(self):
        """Covers: CR-1 (negative)"""
        out, risk = g.change_risk_problems("## What and why\nx\n", [{"filename": "src/api.py"}])
        self.assertTrue(any(r[1] == "CR-1" for r in fails(out)))
        self.assertIsNone(risk)

    def test_CR2_positive_sensitive_path_declared_high(self):
        """Covers: CR-2 (positive)"""
        out, risk = g.change_risk_problems(
            "Risk: high\nCapabilities: governance\nRationale: control-plane change\n",
            [{"filename": ".github/workflows/ci.yml"}],
        )
        self.assertEqual(fails(out), [])
        self.assertEqual(risk, "high")

    def test_CR2_negative_sensitive_path_cannot_claim_low(self):
        """Covers: CR-2 (negative)"""
        out, _ = g.change_risk_problems(
            "Risk: low\nCapabilities: governance\nRationale: small diff\n",
            [{"filename": "standard/RULES.md"}],
        )
        self.assertTrue(any(r[1] == "CR-2" for r in fails(out)))


class Classification(unittest.TestCase):
    def test_SRC5_library_classifies_at_least_T1(self):
        m = {"runtime": "none", "projectKind": "library", "ui": {"kind": "none"},
             "data": {"sensitivity": "none", "regulatedIntegrations": [], "multiTenant": False},
             "size": {"domains": 1, "lifetime": "weeks", "parallelStreams": 1}, "users": {"audience": "internal", "scale": "1-10"}}
        self.assertEqual(g.expected_tier(m), "T1")
        self.assertEqual(g.expected_tier(dict(m, projectKind="tool")), "T0")


if __name__ == "__main__":
    unittest.main()
