# KavoshStart weekly health report (layer H). Embedded into .github/workflows/kavosh-health.yml.
# Also runnable locally: REPO=owner/repo UPDATE_ISSUE=false python3 tooling/src/health.py
import base64
import json
import math
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

# Shared source is embedded by build_workflows.py; not a weaker health-only parser.
from receipts import receipt_scope_report, _json_file  # __EMBED_RECEIPTS__

NOW = datetime.now(timezone.utc)


def api_request(path, method="GET", payload=None, check=True, allow_status=()):
    base = os.environ.get("GITHUB_API_URL", "https://api.github.com").rstrip("/")
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        if check:
            raise RuntimeError("GitHub API token is unavailable")
        return None
    url = path if path.startswith("https://") else f"{base}/{path.lstrip('/')}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = urllib.request.Request(
        url, data=data, method=method,
        headers={"Authorization": f"Bearer {token}",
                 "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28",
                 "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            raw = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        if exc.code in set(allow_status):
            return None
        if not check:
            return None
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"{path}: HTTP {exc.code} {detail}") from exc
    return json.loads(raw) if raw.strip() else None


def gh(path, check=True):
    return api_request(path, check=check)


def paged(path, key=None, max_pages=10):
    items, sep = [], "&" if "?" in path else "?"
    for page in range(1, max_pages + 1):
        data = gh(f"{path}{sep}per_page=100&page={page}")
        batch = data.get(key, []) if key else data
        items += batch
        if len(batch) < 100:
            break
    return items


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def days(s):
    return (NOW - ts(s)).days


def branch_problems(compares, max_age):
    """BR-3 / BR-8 from compare results {branch: compare(default...branch)}: (idle > 7 d, older than max_age, > 50 ahead)."""
    stale, old, ahead = [], [], []
    for name, cmp in compares.items():
        last = cmp["commits"][-1]["commit"]["committer"]["date"] if cmp.get("commits") else None
        if last and days(last) > 7:
            stale.append(name)
        elif last and days(last) > max_age:
            old.append(name)
        if cmp.get("ahead_by", 0) > 50:
            ahead.append(f"{name} (+{cmp['ahead_by']})")
    return stale, old, ahead


IMMUTABLE_LEGACY_RELEASE_TAGS = {"KavoshStart-v1.1.0"}


def non_version_tags(tags):
    """REL-3: require canonical tags, preserving this published immutable legacy release."""
    import re
    return [t for t in tags if t not in IMMUTABLE_LEGACY_RELEASE_TAGS and
            not re.match(r"^v[0-9]+([.][0-9]+[.][0-9]+(-rc[.][0-9]+)?)?$", t)]


AUTOMATION_LABELS = {"kavosh:health", "kavosh:violation", "kavosh:portfolio"}


def type_label_problems(issues, structured=True):
    """WK-1: selected team labels only; automation issues remain exempt."""
    if not structured:
        return []
    out = []
    for i in issues:
        names = {l["name"] for l in i.get("labels", [])}
        if names & AUTOMATION_LABELS:
            continue
        n = sum(1 for x in names if x.startswith("type:"))
        if n != 1:
            out.append(f"#{i['number']} ({n} type labels)")
    return out


def draft_stack_warnings(prs, default_branch="main"):
    """BR-4: Draft stacks may be deep during development, but should be normalized before Ready."""
    return [f"#{p['number']}→{p['base']['ref']}" for p in prs
            if p.get("draft") and p.get("base", {}).get("ref") != default_branch]


def direct_pushes(commits, pulls_for, default_branch="main", guard_passed=None):
    """BR-6: flag commits without a merged PR or verified direct delivery."""
    out = []
    for c in commits:
        msg = (c.get("commit", {}).get("message") or "").partition("\n")[0] if c.get("commit") else ""
        if msg.startswith("chore: scaffold from KavoshStart") and not c.get("parents"):
            continue
        if (guard_passed and (c.get("commit", {}).get("message") or "").rstrip().endswith("\nKavosh-Delivery: direct")
                and guard_passed(c["sha"])):
            continue
        if not any(p.get("merged_at") and p.get("merge_commit_sha") == c["sha"]
                   and p.get("base", {}).get("ref") == default_branch for p in pulls_for(c["sha"])):
            out.append(c["sha"][:7])
    return out


def trailer_ratio(commits):
    """AI-3 (informational): how many default-branch commits carry a Co-Authored-By trailer."""
    total = len(commits)
    with_trailer = sum(1 for c in commits if "co-authored-by:" in (c.get("commit", {}).get("message") or "").lower())
    return with_trailer, total


def monthly_minutes(repo, exact_limit=120):
    """Billable hosted minutes this month. Exact (per job, rounded up) for up to `exact_limit` runs;
    beyond that, the exact per-run average of the sampled runs is extrapolated — marked with "~"."""
    start = NOW.strftime("%Y-%m-01")
    runs = [r for r in paged(f"repos/{repo}/actions/runs?created=%3E%3D{start}", key="workflow_runs", max_pages=20)
            if r.get("status") == "completed" and r.get("conclusion") != "skipped"]
    total, sampled = 0, runs[:exact_limit]
    for run in sampled:
        for job in (gh(f"repos/{repo}/actions/runs/{run['id']}/jobs?per_page=100", check=False) or {}).get("jobs", []):
            if "self-hosted" in (job.get("labels") or []) or not job.get("started_at") or not job.get("completed_at"):
                continue
            secs = (ts(job["completed_at"]) - ts(job["started_at"])).total_seconds()
            if secs > 0:
                total += math.ceil(secs / 60)
    if len(runs) > len(sampled) and sampled:
        return f"~{round(total / len(sampled) * len(runs))}", len(runs)
    return total, len(runs)


def minute_budget_level(used, budget):
    """CI-3 status for billable hosted minutes: ok below 80%, warn through 100%, fail above budget."""
    if budget is None:
        return "warn", None
    used_n = int(str(used).lstrip("~"))
    pct = round(100 * used_n / budget) if budget else (0 if used_n == 0 else 101)
    return (True if pct < 80 else "warn" if pct <= 100 else False), pct


def hosted_minutes_are_billable(visibility, runner):
    """Standard GitHub-hosted minutes are not billable for public repositories; private hosted minutes are."""
    return not (visibility == "public" and runner == "github-hosted")


SEMVER_TAG_RE = re.compile(r"^v([0-9]+)[.]([0-9]+)[.]([0-9]+)$")


def latest_final(repo):
    """REL-1 measures published stable releases, even when recent RCs fill a page."""
    page = 1
    while True:
        batch = gh(f"repos/{repo}/releases?per_page=100&page={page}")
        for release in batch:
            if (not release.get("draft") and not release.get("prerelease")
                    and release.get("published_at") and SEMVER_TAG_RE.fullmatch(release["tag_name"])):
                return release
        if len(batch) < 100:
            return None
        page += 1


def kavoshstart_freshness_level(pinned, latest):
    """STD-1: exact pins stay stable, while an older/newer-than-published pin is visible to health."""
    pm, lm = SEMVER_TAG_RE.fullmatch(pinned or ""), SEMVER_TAG_RE.fullmatch(latest or "")
    if not pm or not lm:
        return "warn"
    return True if tuple(map(int, pm.groups())) == tuple(map(int, lm.groups())) else "warn"


def report_is_green(rows):
    """A health report is green only when no check failed or warned."""
    return all(status == "✅" for status, *_ in rows)


def acceptance_health(scope, issue_for):
    """ACC-2: compute acceptance debt without inventing status outside GitHub."""
    if not isinstance(scope, dict) or scope.get("schemaVersion") != 1 or not isinstance(scope.get("items"), list):
        return {"invalid": True, "total": 0, "active": 0, "accepted": 0, "deferred": 0,
                "open": [], "missing_evidence": [], "defer_problems": [], "oldest": 0}
    open_items, missing, defer_problems, ages = [], [], [], []
    active = accepted = deferred_valid = 0
    for item in scope["items"]:
        if not isinstance(item, dict):
            continue
        aid, owner = item.get("id", "?"), item.get("owner", "")
        if item.get("deferredTo"):
            n = item.get("deferIssue")
            issue = issue_for(n) if isinstance(n, int) else None
            body = (issue or {}).get("body") or ""
            approved = re.search(r"(?im)^\s*Defer-Approved-By:\s*@([^\s]+)\s*$", body)
            if not issue or issue.get("state") != "closed" or not approved or approved.group(1) != owner:
                defer_problems.append(aid)
            else:
                deferred_valid += 1
            continue
        active += 1
        n = item.get("issue")
        issue = issue_for(n) if isinstance(n, int) else None
        if not issue or issue.get("state") != "closed":
            open_items.append(aid)
            if issue and issue.get("created_at"):
                ages.append(days(issue["created_at"]))
            continue
        body = issue.get("body") or ""
        base = (
            re.search(r"(?im)^\s*Acceptance-Merged-SHA:\s*[0-9a-f]{40}\s*$", body),
            re.search(r"(?im)^\s*Acceptance-Evidence-Run:\s*https://github[.]com/\S+/actions/runs/[0-9]+\S*\s*$", body),
            re.search(rf"(?im)^\s*Accepted-By:\s*@{re.escape(owner)}\s*$", body),
        )
        if not all(base):
            missing.append(aid)
        else:
            accepted += 1
    return {"invalid": False, "total": len(scope["items"]), "active": active, "accepted": accepted,
            "deferred": deferred_valid, "open": open_items, "missing_evidence": missing,
            "defer_problems": defer_problems, "oldest": max(ages, default=0)}


def main():
    repo = os.environ["REPO"]
    rows = []

    def add(ok, rule, metric, value, target):
        rows.append(("✅" if ok is True else "⚠️" if ok == "warn" else "❌", rule, metric, value, target))

    info = gh(f"repos/{repo}")
    default = info["default_branch"]
    manifest = {}
    raw = gh(f"repos/{repo}/contents/kavosh.project.json", check=False)
    if raw and raw.get("content"):
        manifest = json.loads(base64.b64decode(raw["content"]).decode("utf-8"))
    limits = manifest.get("limits", {})
    budget = manifest.get("ci", {}).get("monthlyMinutesBudget")
    add(bool(manifest), "SRC-5", "Manifest present", manifest.get("tier", "missing"), "kavosh.project.json")

    # Standard lifecycle. KavoshStart itself executes local current-source workflows, so consumer freshness applies downstream.
    if repo != "bagdeli/KavoshStart" and manifest:
        latest_release = gh("repos/bagdeli/KavoshStart/releases/latest", check=False)
        latest_tag = (latest_release or {}).get("tag_name")
        pinned = manifest.get("kavoshStart")
        if latest_tag:
            add(kavoshstart_freshness_level(pinned, latest_tag), "STD-1", "KavoshStart standard freshness",
                pinned or "missing", f"latest stable {latest_tag}; advisory only, review relevant compatibility or security impact when applicable")
        else:
            add("warn", "STD-1", "KavoshStart standard freshness", pinned or "missing",
                "latest release unavailable; retry during the next health/session preflight")
    if manifest.get("tier") == "T2":
        mode = (manifest.get("acceptance") or {}).get("mode", "none")
        add(mode in ("none", "continuous"), "ACC-2", "Owner-selected acceptance profile",
            mode, "none or continuous scope tracking")

    # Branches
    branches = [b["name"] for b in paged(f"repos/{repo}/branches") if b["name"] != default]
    max_age = int(limits.get("branchMaxAgeDays", 3))
    compares = {}
    for name in branches[:40]:  # a healthy repo has ≤ 10; beyond 40 the count alone is the finding
        cmp = gh(f"repos/{repo}/compare/{default}...{name}", check=False)
        if cmp:
            compares[name] = cmp
    stale, old, ahead = branch_problems(compares, max_age)
    add(len(branches) <= 10, "BR-1", "Branches other than main", len(branches), "≤ 10")
    add(not stale, "BR-3", "Branches idle > 7 days", ", ".join(stale[:8]) or 0, "0")
    add("warn" if old else True, "BR-3", f"Branches older than {max_age} days", ", ".join(old[:8]) or 0, "0")
    add(not ahead, "BR-8", f"Branches > 50 commits ahead of {default}", ", ".join(ahead[:5]) or 0, "0")

    # Pull requests
    prs = paged(f"repos/{repo}/pulls?state=open")
    ready = [p for p in prs if not p["draft"] and p["user"]["type"] != "Bot"]
    max_ready = int(limits.get("maxOpenReadyPRs", 3))
    drafts = [f"#{p['number']}" for p in prs if p["draft"] and days(p["updated_at"]) > 7]
    ready_off = [f"#{p['number']}→{p['base']['ref']}" for p in ready if p["base"]["ref"] != default]
    draft_stacks = draft_stack_warnings(prs, default)
    add(len(ready) <= max_ready, "PR-8", "Open ready PRs", len(ready), f"≤ {max_ready}")
    add(not drafts, "PR-9", "Drafts idle > 7 days", ", ".join(drafts) or 0, "0")
    add(len(ready_off) <= 1, "BR-4", f"Ready PRs not targeting {default}", ", ".join(ready_off) or 0, "≤ 1 immediately mergeable parent")
    add("warn" if draft_stacks else True, "BR-4", "Draft PR stacks", ", ".join(draft_stacks) or 0, "normalize before Ready")

    # Issues
    issues = [i for i in paged(f"repos/{repo}/issues?state=open") if "pull_request" not in i]
    structured = (manifest.get("review") or {}).get("teamProcess") is True
    mistyped = type_label_problems(issues, structured)
    noisy = [f"#{i['number']} ({i['comments']})" for i in issues if i["comments"] > 30]
    viol = [f"#{i['number']}" for i in issues if any(l["name"] == "kavosh:violation" for l in i["labels"])]
    add(not mistyped, "WK-1", "Issue type labels (team opt-in)", (", ".join(mistyped[:12]) or "all") if structured else "not selected", "all when selected")
    add(not noisy, "WK-2", "Issues with > 30 comments", ", ".join(noisy) or 0, "0")
    add(not viol, "PR-7", "Open violation issues", ", ".join(viol) or 0, "0")

    if manifest.get("acceptance", {}).get("mode", "none") == "continuous":
        scope_raw = gh(f"repos/{repo}/contents/acceptance/scope.json?ref={default}", check=False)
        scope = None
        if scope_raw and scope_raw.get("content"):
            try:
                scope = json.loads(base64.b64decode(scope_raw["content"]).decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                scope = None
        cache = {}
        def acceptance_issue(number):
            if not isinstance(number, int):
                return None
            if number not in cache:
                cache[number] = gh(f"repos/{repo}/issues/{number}", check=False)
            return cache[number]
        debt = acceptance_health(scope, acceptance_issue)
        add(not debt["invalid"] and debt["total"] > 0, "ACC-2", "Acceptance scope", debt["total"], "> 0 valid items")
        add("warn" if debt["open"] else True, "ACC-2", "Open acceptance debt",
            ", ".join(debt["open"][:12]) or 0, "close continuously before release")
        add(not debt["missing_evidence"], "ACC-2", "Closed items missing base evidence",
            ", ".join(debt["missing_evidence"][:12]) or 0, "0")
        add(not debt["defer_problems"], "ACC-2", "Incomplete deferrals",
            ", ".join(debt["defer_problems"][:12]) or 0, "0")
        ratio = round(100 * debt["accepted"] / debt["active"]) if debt["active"] else 0
        add("warn" if debt["active"] and ratio < 80 else True, "ACC-2", "Declared acceptance marker closure (not verified)",
            f"{debt['accepted']}/{debt['active']} ({ratio}%), deferred={debt['deferred']}", "≥ 80% during delivery; 100% at Release")
        add("warn" if debt["oldest"] > 14 else True, "ACC-2", "Oldest open acceptance item",
            f"{debt['oldest']} d", "≤ 14 d")
        try:
            candidate = (gh(f"repos/{repo}/branches/{default}").get("commit") or {}).get("sha")
            proof_manifest = _json_file(repo, "kavosh.project.json", candidate, gh)
            proof_scope = _json_file(repo, "acceptance/scope.json", candidate, gh)
            proof = receipt_scope_report(repo, candidate, proof_manifest, proof_scope, gh)
        except (RuntimeError, OSError, ValueError, TypeError):
            proof = {"verified": [], "deferred": [], "problems": ["receipt verification unavailable"]}
        add(not proof["problems"], "ACC-2", "Verified scope and checks (same verifier as Release)",
            f"{len(proof['verified'])} verified, {len(proof['deferred'])} verified defers; "
            + "; ".join(proof["problems"][:8]), "all scoped evidence verified before Release")
        recent_closed = paged(f"repos/{repo}/pulls?state=closed&sort=updated&direction=desc", max_pages=2)
        unmapped = [f"#{p['number']}" for p in recent_closed
                    if p.get("merged_at") and days(p["merged_at"]) <= 30 and p.get("user", {}).get("type") != "Bot"
                    and not re.search(r"(?im)^#+\s*Acceptance mapping\s*$", p.get("body") or "")]
        add("warn" if unmapped else True, "ACC-2", "Merged PRs without acceptance mapping (30 d)",
            ", ".join(unmapped[:12]) or 0, "0 after continuous profile adoption")

    # CI, last 7 days
    since = (NOW - timedelta(days=7)).strftime("%Y-%m-%d")
    runs = [r for r in paged(f"repos/{repo}/actions/runs?created=%3E%3D{since}", key="workflow_runs", max_pages=5)
            if r["status"] == "completed" and r["conclusion"] != "skipped"]
    canc = sum(r["conclusion"] == "cancelled" for r in runs)
    main_runs = [r for r in runs if r["head_branch"] == default and r["event"] == "push"]
    rate = round(100 * canc / len(runs)) if runs else 0
    add(rate < 10, "CI-4", "CI cancelled rate (7 d)", f"{rate}% of {len(runs)}", "< 10%")
    if main_runs:
        ok_rate = round(100 * sum(r["conclusion"] == "success" for r in main_runs) / len(main_runs))
        add(ok_rate > 90, "CI-8", f"CI success on {default} (7 d)", f"{ok_rate}% of {len(main_runs)}", "> 90%")

    # Direct pushes and agent attribution on the default branch (BR-6, AI-3)
    commits = gh(f"repos/{repo}/commits?sha={default}&since={since}T00:00:00Z&per_page=100") or []
    def guard_passed(sha):
        data = gh(f"repos/{repo}/commits/{sha}/check-runs?per_page=100", check=False) or {}
        checks = [r for r in data.get("check_runs", []) if r.get("name") == "main-guard / main-guard"
                  and r.get("head_sha") == sha and (r.get("app") or {}).get("slug") == "github-actions"]
        return bool(checks) and all(r.get("status") == "completed" and r.get("conclusion") == "success"
                                    for r in checks)
    direct = direct_pushes(commits, lambda sha: gh(f"repos/{repo}/commits/{sha}/pulls", check=False) or [],
                           default, guard_passed)
    add(not direct, "BR-6", f"Unverified pushes to {default} (7 d)", ", ".join(direct[:10]) or 0, "0")
    month = gh(f"repos/{repo}/commits?sha={default}&since={(NOW - timedelta(days=30)).strftime('%Y-%m-%d')}T00:00:00Z&per_page=100") or []
    attributed, total = trailer_ratio(month)
    add(True, "AI-3", f"Commits on {default} with Co-Authored-By (30 d)", f"{attributed} of {total}",
        "informational: every agent-written change must carry one")

    # Minutes. Standard GitHub-hosted runners are free/unlimited for public repositories; budgets guard billable paths.
    used, nruns = monthly_minutes(repo)
    visibility = manifest.get("visibility")
    runner = manifest.get("ci", {}).get("runner")
    if hosted_minutes_are_billable(visibility, runner):
        level, pct = minute_budget_level(used, budget)
        if budget is not None:
            add(level, "CI-3", "Billable hosted minutes this month (estimate)",
                f"{used} of {budget} ({pct}%, {nruns} runs)", "≤ budget")
        else:
            add(level, "CI-3", "Billable hosted minutes this month (estimate)",
                f"{used} ({nruns} runs), no budget in manifest", "set ci.monthlyMinutesBudget")
    else:
        add(True, "CI-3", "Public standard hosted minutes",
            f"{used} observed across {nruns} runs", "free/unlimited; storage and larger runners remain separately governed")

    # Releases and tags
    rel = latest_final(repo)
    tags = [t["name"] for t in paged(f"repos/{repo}/tags")]
    bad_tags = non_version_tags(tags)
    tier = manifest.get("tier", "T1")
    if rel:
        age = days(rel["published_at"])
        add(True if tier == "T0" or age <= 30 else "warn", "REL-1", "Latest final release", f"{rel['tag_name']} ({age} d ago)", "≤ 30 d (T1/T2)")
    else:
        add("warn", "REL-1", "Latest final release", "no published final", "exists")
    add(not bad_tags, "REL-3", "Non-version tags", ", ".join(bad_tags) or 0, "0")

    fails = sum(r[0] == "❌" for r in rows)
    body = [f"# Repository health — {NOW:%Y-%m-%d}", "",
            f"Generated weekly by KavoshStart `kavosh-health`. **{fails} failing.** Review failures in existing work; create a new task only for an actionable uncovered defect. Warnings are not new release gates.", "",
            "| | Rule | Metric | Value | Target |", "|---|---|---|---|---|"]
    body += [f"| {s} | {r} | {m} | {v} | {t} |" for s, r, m, v, t in rows]
    text = "\n".join(body) + "\n"
    print(text)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(text)
    if os.environ.get("UPDATE_ISSUE", "true") == "true":
        api_request(f"repos/{repo}/labels", method="POST",
                    payload={"name": "kavosh:health", "color": "0E8A16",
                             "description": "KavoshStart weekly repository health"},
                    allow_status=(422,))
        label = urllib.parse.quote("kavosh:health", safe="")
        found = api_request(f"repos/{repo}/issues?labels={label}&state=open&per_page=100") or []
        found = [item for item in found if "pull_request" not in item]
        if report_is_green(rows):
            if found:
                number = found[0]["number"]
                api_request(f"repos/{repo}/issues/{number}", method="PATCH",
                            payload={"state": "closed", "state_reason": "completed"})
                api_request(f"repos/{repo}/issues/{number}/comments", method="POST",
                            payload={"body": "Latest weekly health report is fully green; reopening a new issue if a future report finds a problem."})
        elif found:
            api_request(f"repos/{repo}/issues/{found[0]['number']}", method="PATCH", payload={"body": text})
        else:
            api_request(f"repos/{repo}/issues", method="POST",
                        payload={"title": "Repository health (KavoshStart)",
                                 "labels": ["kavosh:health"], "body": text})


if __name__ == "__main__":
    main()
