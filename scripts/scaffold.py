#!/usr/bin/env python3
"""Scaffold a Kavosh project from KavoshStart templates (START.md §1 step 4, §2 step 4).

    python3 scripts/scaffold.py <repo-dir>            # NEW: target must contain kavosh.project.json
    python3 scripts/scaffold.py <repo-dir> --adopt    # ADOPT: existing files get a *.kavosh-new sibling
    python3 scripts/scaffold.py <repo-dir> --dry-run  # show what would happen

Layers, later wins inside the template set (never over existing files in the target):
    common  →  tier/T1 (for T1 and T2)  →  tier/T2 (for T2)  →  runtime/server (server, static)
(runtime none/desktop: release.yml gets package: true — assets are built by kavosh-release)
"""
import json
import re
import stat
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Reuse the exact stdlib-only validator used by published Governance rather than
# creating a second scaffold schema or adding a toolchain dependency.
sys.path.insert(0, str(ROOT / "tooling" / "src"))
from governance import SCHEMA, capability_profile_problems, validate  # noqa: E402

TEMPLATES = ROOT / "templates"
SELF_STANDARD_REPO = "bagdeli/KavoshStart"
KAVOSHSTART_TAG_RE = re.compile(r"^v[0-9]+[.][0-9]+[.][0-9]+$")
PLACEHOLDER = re.compile(r"\{\{([A-Z_]+)\}\}")
EXECUTABLE = {".githooks/pre-push", ".githooks/pre-commit", "deploy/kavosh-deploy.sh"}


def validate_standard_pin(manifest: dict) -> None:
    """Fail closed before rendering templates if the standard identity/pin is ambiguous."""
    repo, pin = manifest.get("repo"), manifest.get("kavoshStart")
    if repo == SELF_STANDARD_REPO:
        if pin != "self":
            raise SystemExit("canonical KavoshStart must use kavoshStart 'self'")
        return
    if pin == "self":
        raise SystemExit(f"kavoshStart 'self' is reserved for {SELF_STANDARD_REPO}; consumers must pin vX.Y.Z")
    if not isinstance(pin, str) or not KAVOSHSTART_TAG_RE.fullmatch(pin):
        raise SystemExit(f"consumer kavoshStart must be an exact release tag vX.Y.Z, got {pin!r}; resolve the latest stable release before scaffold")


def validate_manifest(manifest: dict) -> None:
    """Fail before writing any files: invalid intake cannot become a broken scaffold."""
    problems = validate(manifest, SCHEMA)
    if problems:
        raise SystemExit("SRC-5: fix manifest before scaffolding: " + "; ".join(problems[:8]))

    for level, rule, _, detail in capability_profile_problems(manifest):
        if level == "fail":
            raise SystemExit(f"{rule}: fix manifest before scaffolding: {detail}")


def layers(manifest: dict) -> list:
    out = ["common"]
    if manifest["tier"] in ("T1", "T2"):
        out.append("tier/T1")
    if manifest["tier"] == "T2":
        out.append("tier/T2")
    if manifest["runtime"] in ("server", "static"):
        out.append("runtime/server")
    return out


def values(m: dict) -> dict:
    ui = m.get("ui", {})
    stack = m.get("stack", {})
    database = "`stack.database`" if "database" in stack else "در مانیفست مشخص نشده است."
    if stack.get("database") == "sqlserver":
        if "sqlServer" in stack:
            database += "، ویرایش و نسخهٔ منتخب مالک در `stack.sqlServer`"
        else:
            database += "، مشخصات نصب موجود را حفظ کنید."
    slug = re.sub(r"[^a-z0-9]+", "-", m["repo"].split("/")[-1].lower()).strip("-")
    # CI-1: the manifest selects the runner; private GitHub-hosted jobs require per-run authorization.
    runner = m.get("ci", {}).get("runner", "github-hosted")
    if runner == "self-hosted":
        labels = m.get("ci", {}).get("runnerLabels") or (
            ["self-hosted", "linux", "x64"]
            if m.get("visibility") == "private" and not (m.get("review") or {}).get("teamProcess")
            else ["self-hosted", "linux", "x64", slug])
    else:
        labels = ["ubuntu-latest"]
    return {
        "NAME": m["name"],
        "REPO": m["repo"],
        "SLUG": slug,
        "OWNER": m.get("owner") or m["repo"].split("/")[0],
        "SUMMARY": m["summary"],
        "TIER": m["tier"],
        "DATABASE_CHOICE": database,
        "LOGIN_POLICY": (
            "برای همهٔ کاربران انسانی الزامی است. پیش از عملیات پرخطر، تازگی احراز را بسنجید."
            if m["tier"] == "T2" else
            "برای پروژهٔ بزرگ، حساب ممتاز یا عملیات پرخطر الزامی است و در حالت عادی کم‌خطر اختیاری است."
        ),
        "CI_TIMEOUT": {"T0": "10", "T1": "15", "T2": "20"}.get(m.get("tier"), "10"),
        "RUNTIME": m["runtime"],
        "KAVOSHSTART": m["kavoshStart"],
        "DESIGN_SYSTEM": (
            f"{ui['designSystem']['package']}@{ui['designSystem']['version']}"
            if isinstance(ui.get("designSystem"), dict) else "(not selected)"
        ),
        "UI_KIND": ui.get("kind", "none"),
        "DEPLOY_METHOD": m.get("deploy", {}).get("method", "none"),
        "BUDGET": str(m.get("ci", {}).get("monthlyMinutesBudget", "")),
        "PACKAGE": "true" if m.get("deploy", {}).get("method") == "release-artifact" else "false",
        "CI_WORKFLOW": m.get("ci", {}).get("requiredWorkflow") or ".github/workflows/ci.yml",
        # RUNS_ON_JSON goes inside a YAML single-quoted scalar; escape apostrophes
        # without altering the JSON obtained *after* YAML parsing.
        "RUNS_ON_JSON": json.dumps(labels, separators=(",", ":")).replace("'", "''"),
        # JSON flow arrays are valid YAML and safely quote labels containing YAML syntax.
        "RUNS_ON_YAML": json.dumps(labels, separators=(",", ":")) if labels != ["ubuntu-latest"] else "ubuntu-latest",
        "PRIVATE_HOSTED": "true" if m.get("visibility") == "private" and m.get("ci", {}).get("runner") == "github-hosted" else "false",
        "SELF_HOSTED": "true" if m.get("ci", {}).get("runner") == "self-hosted" else "false",
    }


def include_template(layer: str, rel: str, manifest: dict) -> bool:
    """Only copy material that applies to the selected project."""
    if rel == ".github/workflows/ai-review.yml":
        return False  # Exclude retired template overlays.
    if layer == "runtime/server" and rel == ".github/workflows/rc-test-staging.yml":
        return False  # Source template; installed only at the selected callerWorkflow path.
    if layer == "common" and rel == "docs/THIRD_PARTY.md":
        return False  # Optional inventory only for an actual distribution/legal use case.
    if rel == "acceptance/security/receipt-policy.json":
        return False  # Custom technical mappings bring their own real policy.
    if layer == "tier/T2" and rel.startswith("acceptance/"):
        return (manifest.get("acceptance") or {}).get("mode") == "continuous"
    # Keep architecture facts in PROJECT.md; a template library is not a task list.
    team = (manifest.get("review") or {}).get("teamProcess") is True
    if not team and (rel.startswith("specs/") or rel.startswith("docs/architecture/")
                     or (rel.startswith(".github/ISSUE_TEMPLATE/") and not rel.endswith(("bug.yml", "config.yml")))
                     or rel in ("docs/decisions/0000-template.md", "docs/decisions/0001-adopt-kavoshstart.md")):
        return False
    if layer == "runtime/server" and (manifest.get("deploy") or {}).get("method") not in ("pull-build", "pull-image"):
        # Custom/native adapters own their runtime; do not install Compose, .env,
        # systemd or the standard pull-deployer's runbook under another adapter.
        return rel.startswith(".github/workflows/")
    if rel == "docs/runbooks/local-validation.md":
        return (manifest.get("ci") or {}).get("runner") == "none"
    return True


def render(text: str, vals: dict, rel: str) -> str:
    missing = sorted({k for k in PLACEHOLDER.findall(text) if k not in vals})
    if missing:
        raise SystemExit(f"{rel}: unknown placeholders {missing}")
    return PLACEHOLDER.sub(lambda mt: vals[mt.group(1)], text)


def render_job_runners(text: str, rel: str, manifest: dict) -> str:
    """Honor selected per-job labels in generated callers without changing other jobs."""
    overrides = (manifest.get("ci") or {}).get("runnerJobLabels") or {}
    for key, labels in overrides.items():
        path, separator, job = key.rpartition("#")
        if not separator or path != rel:
            continue  # A consumer-owned workflow may be added after scaffold.
        pattern = re.compile(r"(?ms)^  " + re.escape(job) + r":.*?(?=^  [A-Za-z0-9_-]+:|\Z)")
        def replace(match):
            block = match.group(0)
            selector = json.dumps(labels, separators=(",", ":"))
            # A reusable workflow input is JSON text; a concrete job uses an array.
            value = "'" + selector.replace("'", "''") + "'" if re.search(r"(?m)^    uses:", block) else selector
            return re.sub(r"(?m)^( +runs-on:).*$", lambda m: m.group(1) + " " + value, block)
        text = pattern.sub(replace, text)
    return text


def check_new_stack(target: Path, manifest: dict) -> None:
    """Validate NEW intake fields. The agent verifies the actual owner choices."""
    stack = manifest["stack"]
    if stack.get("database") == "sqlserver" and "sqlServer" not in stack:
        raise SystemExit(
            "SRC-8 C4: ask the owner which SQL Server edition (Express, Standard, Enterprise) "
            f"fits {manifest['tier']} and the workload. Record stack.sqlServer.edition and "
            "stack.sqlServer.version using the latest compatible supported release year by preference."
        )
    languages = stack["languages"]
    frameworks = stack.get("frameworks", [])
    if any(not item.strip() for item in languages + frameworks):
        raise SystemExit("SRC-8: empty stack entries are not valid technology decisions")
    if (languages[0].strip().lower() in {"csharp", "c#", "fsharp", "f#", "vb.net"}
            and frameworks and frameworks[0].strip().lower() in
            {"dotnet", ".net", "aspnetcore", "asp.net core", "blazor", "maui", "wpf", "winforms"}):
        return
    record = target / "docs/decisions/stack-exception.json"
    failure = "SRC-8: select .NET or record management approval (intake/STACK-DECISION.md)"
    try:
        if not record.resolve().is_relative_to(target.resolve()):
            raise SystemExit(failure)
        decision = json.loads(record.read_text(encoding="utf-8"))
    except (OSError, ValueError, RuntimeError):
        raise SystemExit(failure) from None
    if (not isinstance(decision, dict) or decision.get("repo") != manifest["repo"]
            or decision.get("languages") != languages or decision.get("frameworks") != frameworks):
        raise SystemExit(failure)
    for field in ("reason", "approvedBy", "evidence"):
        value = decision.get(field)
        if (not isinstance(value, str) or not value.strip() or "<" in value
                or value.strip().casefold() in {"pending", "todo", "tbd", "n/a", "none"}):
            raise SystemExit(failure)
    print("SRC-8: verify management authority and decision evidence before proceeding.")


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    adopt, dry = "--adopt" in sys.argv, "--dry-run" in sys.argv
    unknown = [a for a in sys.argv[1:] if a.startswith("--") and a not in ("--adopt", "--dry-run")]
    if unknown:
        raise SystemExit("unknown scaffold option: " + ", ".join(unknown))
    if len(args) != 1:
        print(__doc__)
        return 2
    target = Path(args[0]).resolve()
    mpath = target / "kavosh.project.json"
    if not mpath.exists():
        raise SystemExit(f"{mpath} not found — complete the intake first (START.md §1 steps 1–3)")
    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    validate_standard_pin(manifest)
    validate_manifest(manifest)
    if not adopt:
        check_new_stack(target, manifest)
    runner = manifest.get("ci", {}).get("runner")
    if manifest.get("visibility") == "private" and runner != "self-hosted" and (
            set(manifest.get("ci", {})) & {"runnerLabels", "runners", "trustModelADR"}):
        raise SystemExit("CI-1: hosted/local-only CI cannot contain self-hosted runner fields")
    if runner == "none" and not (manifest.get("tier") == "T1" and manifest.get("runtime") == "static"):
        raise SystemExit("CI-1: local-only 'none' is supported only for T1/static")
    vals = values(manifest)

    plan = {}  # rel -> source file (later layers override earlier ones)
    for layer in layers(manifest):
        base = TEMPLATES / layer
        if base.exists():
            for f in sorted(base.rglob("*")):
                if f.is_file():
                    rel = f.relative_to(base).as_posix()
                    if not include_template(layer, rel, manifest):
                        continue
                    if manifest.get("ci", {}).get("runner") == "none" and rel.startswith(".github/workflows/"):
                        continue
                    if rel == ".github/workflows/rc.yml" and "test" not in manifest.get("deploy", {}).get("environments", []):
                        continue
                    if manifest.get("deploy", {}).get("method") == "custom" and layer == "runtime/server" and rel.startswith("deploy/"):
                        continue
                    plan[rel] = f

    # The legacy Test RC caller remains byte-for-byte unchanged unless a project
    # explicitly opts into REL-7's stricter installed-Test staging contract.
    staging = (manifest.get("release") or {}).get("testStaging")
    if staging is not None:
        deploy = manifest.get("deploy") or {}
        if (manifest.get("runtime") != "server"
                or deploy.get("method") not in ("pull-build", "pull-image")
                or "test" not in (deploy.get("environments") or [])
                or (manifest.get("release") or {}).get("strategy") != "release-please"
                or (manifest.get("acceptance") or {}).get("mode") != "continuous"):
            raise SystemExit(
                "REL-7 NOT_SUPPORTED: Test staging caller requires server runtime, "
                "Test pull-build/pull-image, release-please and continuous acceptance"
            )
        caller = staging["callerWorkflow"]  # Already checked by canonical manifest schema.
        if ".github/workflows/rc.yml" not in plan:
            raise SystemExit("REL-7: Test RC caller template is unavailable")
        if caller != ".github/workflows/rc.yml" and caller in plan:
            raise SystemExit(f"REL-7: selected callerWorkflow conflicts with scaffold output: {caller}")
        plan.pop(".github/workflows/rc.yml")
        plan[caller] = TEMPLATES / "runtime/server/.github/workflows/rc-test-staging.yml"

    created, conflicts = [], []
    blocked_review = False
    for rel, src in sorted(plan.items()):
        text = render(src.read_text(encoding="utf-8"), vals, rel)
        if rel == ".github/dependabot.yml":
            # Actions only by default; add native ecosystems when their real
            # dependency files exist, not merely because a Tier is T1/T2.
            text = render((TEMPLATES / "common" / rel).read_text(encoding="utf-8"), vals, rel)
        text = render_job_runners(text, rel, manifest)
        dest = target / rel
        if dest.exists():
            if not adopt:
                conflicts.append(rel)
                continue
            dest = dest.with_name(dest.name + ".kavosh-new")
            conflicts.append(rel)
            if dest.exists():
                blocked_review = True
                print("  ! preserved existing review file:", dest.relative_to(target).as_posix())
                continue
        if not dry:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(text, encoding="utf-8", newline="\n")
            if rel in EXECUTABLE:
                dest.chmod(dest.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        created.append(dest.relative_to(target).as_posix())

    print(f"KavoshStart {manifest['kavoshStart']} · {manifest['tier']} / {manifest['runtime']} · layers: {', '.join(layers(manifest))}")
    print(f"{'would write' if dry else 'written'}: {len(created)} files")
    for c in created:
        print("  +", c)
    if conflicts:
        verb = "merge by hand (see *.kavosh-new)" if adopt else "SKIPPED — already exist (use --adopt to write *.kavosh-new)"
        print(f"{len(conflicts)} existing files, {verb}:")
        for c in conflicts:
            print("  !", c)
    todo = [p.relative_to(target).as_posix() for p in target.rglob("*")
            if p.is_file() and ".git" not in p.parts and "TODO(kavosh)" in p.read_text(encoding="utf-8", errors="ignore")] if not dry else []
    if todo:
        print(f"Next: replace TODO(kavosh) markers in {len(todo)} files, make `make check` pass, then run install-agent-guards.sh")
    return 1 if blocked_review or (conflicts and not adopt) else 0


if __name__ == "__main__":
    sys.exit(main())
