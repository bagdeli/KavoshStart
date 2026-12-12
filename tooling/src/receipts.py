"""ACC-2/3 receipt verifier shared by Health and Release; stdlib, read-only.

Use the scoped owner's GitHub Issue closure, source-bound Actions results and
any explicitly mapped technical evidence. Health and Release share this code.
It never downloads or follows an arbitrary evidence URL.
"""
import base64
import hashlib
import json
import re
from datetime import datetime, timedelta, timezone

RECEIPT_KINDS = ("ci", "test", "ui", "security", "migration")
RECEIPT_MARKERS = {k: f"Acceptance-{k.title() if k != 'ui' else 'UI'}-Evidence" for k in RECEIPT_KINDS}
RECEIPT_MARKERS["ci"] = "Acceptance-CI-Receipt"
RECEIPT_POLICY = "acceptance/security/receipt-policy.json"
RECEIPT_SHA = re.compile(r"^[0-9a-f]{40}$")
RECEIPT_DIGEST = re.compile(r"^sha256:[0-9a-f]{64}$")
# Generic automation identities cannot authenticate a custom evidence payload.
SHARED_APPS = {15368, 1144995}  # github-actions, chatgpt-codex-connector
CONTROL_PATHS = ("kavosh.project.json", "acceptance", ".github", ".gitattributes", ".gitmodules")



# Base source provenance is part of the SAME H/G proof evaluator.
ACCEPTANCE_SHA_RE = re.compile(r"^[0-9a-f]{40}$")
ACCEPTANCE_RELEASE_RE = re.compile(r"^v([0-9]+)[.]([0-9]+)[.]([0-9]+)$")
ACCEPTANCE_RUN_URL = re.compile(r"^https://github[.]com/([^/]+/[^/]+)/actions/runs/([0-9]+)(?:[/?#].*)?$")


def _json_file(repo, path, sha, api):
    raw = api(f"repos/{repo}/contents/{path}?ref={sha}")
    encoded = raw.get("content") if isinstance(raw, dict) else None
    if not encoded:
        raise RuntimeError(f"missing {path} at candidate SHA")
    try:
        return receipt_json(base64.b64decode(encoded).decode("utf-8"))
    except (ValueError, UnicodeDecodeError) as exc:
        raise RuntimeError(f"invalid JSON in {path}: {exc}") from exc


def _marker(body, name):
    # Horizontal whitespace only: an empty field must not consume the next line.
    # Duplicate values are ambiguous, even when both happen to agree.
    values = re.findall(rf"(?im)^[ \t]*{re.escape(name)}:[ \t]*([^\r\n]*)\r?$", body or "")
    return (values[0].strip() or None) if len(values) == 1 else None


def acceptance_run_problems(repo, merged_sha, body, workflow, api):
    """Bind base CI evidence to an approved workflow and the accepted source tree.

    This validates source provenance, not the semantic coverage of typed evidence
    URLs or the human identity behind an editable Accepted-By marker.
    """
    url = _marker(body, "Acceptance-Evidence-Run")
    match = ACCEPTANCE_RUN_URL.fullmatch(url or "")
    if not match or match.group(1).lower() != repo.lower():
        return ["missing same-repository Actions Acceptance-Evidence-Run"]
    if not isinstance(workflow, str) or not re.fullmatch(r"[.]github/workflows/[A-Za-z0-9._-]+[.]ya?ml", workflow):
        raise ValueError("invalid required workflow path")
    run = api(f"repos/{repo}/actions/runs/{match.group(2)}") or {}
    problems = []
    if run.get("status") != "completed" or run.get("conclusion") != "success":
        problems.append("referenced Actions evidence run is not successful")
    if str(run.get("id")) != match.group(2):
        problems.append("referenced Actions evidence run identity does not match")
    if (run.get("repository") or {}).get("full_name", "").lower() != repo.lower():
        problems.append("evidence run repository does not match")
    if (run.get("head_repository") or {}).get("full_name", "").lower() != repo.lower():
        problems.append("evidence source repository does not match")
    path = run.get("path")
    if not isinstance(path, str) or path.split("@", 1)[0] != workflow:
        problems.append("evidence run is not the declared required CI workflow")
    source = run.get("head_sha")
    if not isinstance(source, str) or not ACCEPTANCE_SHA_RE.fullmatch(source):
        return problems + ["evidence run has no valid source SHA"]
    if not isinstance(merged_sha, str) or not ACCEPTANCE_SHA_RE.fullmatch(merged_sha):
        return problems + ["cannot bind evidence without a valid accepted merged SHA"]
    if source == merged_sha:
        return problems

    # Squash changes commit identity. Permit a PR-head receipt only with explicit
    # merged-PR provenance AND identical full Git trees; ancestry alone is not proof.
    pr_number = _marker(body, "Acceptance-Evidence-PR")
    if not pr_number or not re.fullmatch(r"[1-9][0-9]*", pr_number):
        return problems + ["evidence source SHA differs from accepted merged SHA; verified Acceptance-Evidence-PR required"]
    pr = api(f"repos/{repo}/pulls/{pr_number}") or {}
    base, head = pr.get("base") or {}, pr.get("head") or {}
    if (not pr.get("merged_at") or pr.get("merge_commit_sha") != merged_sha
            or base.get("ref") != "main" or head.get("sha") != source
            or (base.get("repo") or {}).get("full_name", "").lower() != repo.lower()
            or (head.get("repo") or {}).get("full_name", "").lower() != repo.lower()):
        return problems + ["evidence PR does not prove the exact accepted squash/source relationship"]
    trees = []
    for commit_sha in (source, merged_sha):
        commit = api(f"repos/{repo}/git/commits/{commit_sha}") or {}
        tree = (commit.get("tree") or {}).get("sha")
        if commit.get("sha") != commit_sha or not isinstance(tree, str) or not ACCEPTANCE_SHA_RE.fullmatch(tree):
            return problems + ["source tree identity unavailable for evidence PR"]
        trees.append(tree)
    if trees[0] != trees[1]:
        problems.append("PR evidence tree differs from accepted merge; collect merged-source CI evidence")
    return problems


def acceptance_source_reasons(repo, sha, api):
    """ACC-3: release-readiness from versioned scope + live GitHub Issue/Actions evidence."""
    manifest = _json_file(repo, "kavosh.project.json", sha, api)
    if manifest.get("acceptance", {}).get("mode", "none") != "continuous":
        return []
    scope = _json_file(repo, "acceptance/scope.json", sha, api)
    reasons = []
    if scope.get("schemaVersion") != 1:
        reasons.append("acceptance scope schemaVersion must be 1")
    target = scope.get("targetRelease")
    tm = ACCEPTANCE_RELEASE_RE.fullmatch(target or "")
    if not tm:
        reasons.append("acceptance targetRelease must match vX.Y.Z")
    items = scope.get("items")
    if not isinstance(items, list) or not items:
        return reasons + ["continuous acceptance scope must contain at least one item"]
    target_tuple = tuple(map(int, tm.groups())) if tm else None
    seen = set()
    marker_for = {
        "test": "Acceptance-Test-Evidence",
        "ui": "Acceptance-UI-Evidence",
        "security": "Acceptance-Security-Evidence",
        "migration": "Acceptance-Migration-Evidence",
    }
    for item in items:
        if not isinstance(item, dict):
            reasons.append("acceptance scope contains a non-object item")
            continue
        aid = item.get("id") or "<missing-id>"
        if aid in seen:
            reasons.append(f"{aid}: duplicate acceptance ID")
            continue
        seen.add(aid)
        owner = item.get("owner")
        issue_no = item.get("issue")
        risk = item.get("risk")
        evidence = item.get("evidence") if isinstance(item.get("evidence"), list) else []
        if not isinstance(owner, str) or not owner:
            reasons.append(f"{aid}: invalid owner")
            continue
        if risk not in ("low", "medium", "high", "critical"):
            reasons.append(f"{aid}: invalid risk")
            continue
        if not evidence or "ci" not in evidence:
            reasons.append(f"{aid}: evidence must include ci")
            continue
        if risk in ("high", "critical") and "test" not in evidence:
            reasons.append(f"{aid}: high/critical risk requires test evidence")
            continue
        deferred = item.get("deferredTo")
        if deferred:
            dm = ACCEPTANCE_RELEASE_RE.fullmatch(deferred) if isinstance(deferred, str) else None
            defer_issue = item.get("deferIssue")
            if not dm or not target_tuple or tuple(map(int, dm.groups())) <= target_tuple:
                reasons.append(f"{aid}: invalid deferredTo")
                continue
            if not isinstance(defer_issue, int) or defer_issue <= 0:
                reasons.append(f"{aid}: deferIssue required")
                continue
            issue = api(f"repos/{repo}/issues/{defer_issue}")
            if issue.get("state") != "closed":
                reasons.append(f"{aid}: defer approval issue #{defer_issue} is not closed")
                continue
            approved = _marker(issue.get("body") or "", "Defer-Approved-By")
            if _marker(issue.get("body"), "Defer-To") != deferred:
                reasons.append(f"{aid}: Defer-To must match the scoped future release")
            if approved != f"@{owner}":
                reasons.append(f"{aid}: defer is not approved by @{owner}")
            continue

        if not isinstance(issue_no, int) or issue_no <= 0:
            reasons.append(f"{aid}: invalid canonical issue")
            continue
        issue = api(f"repos/{repo}/issues/{issue_no}")
        body = issue.get("body") or ""
        if issue.get("state") != "closed":
            reasons.append(f"{aid}: acceptance issue #{issue_no} is not closed")
            continue
        accepted_by = _marker(body, "Accepted-By")
        if accepted_by != f"@{owner}":
            reasons.append(f"{aid}: missing Accepted-By: @{owner}")
        merged_sha = _marker(body, "Acceptance-Merged-SHA")
        if not merged_sha or not ACCEPTANCE_SHA_RE.fullmatch(merged_sha):
            reasons.append(f"{aid}: missing valid Acceptance-Merged-SHA")
        else:
            cmp = api(f"repos/{repo}/compare/{merged_sha}...{sha}")
            if cmp.get("status") not in ("ahead", "identical"):
                reasons.append(f"{aid}: merged SHA is not an ancestor of candidate")
        workflow = (manifest.get("ci") or {}).get("requiredWorkflow") or ".github/workflows/ci.yml"
        for problem in acceptance_run_problems(repo, merged_sha, body, workflow, api):
            reasons.append(f"{aid}: {problem}")
        for ev in evidence:
            marker = marker_for.get(ev)
            if marker and not native_steps(item, ev) and not re.match(r"^https://\S+$", _marker(body, marker) or ""):
                reasons.append(f"{aid}: missing {marker}")
    return reasons

def receipt_digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return "sha256:" + hashlib.sha256(raw.encode("utf-8")).hexdigest()


def receipt_marker(body, name):
    values = re.findall(rf"(?im)^[ \t]*{re.escape(name)}:[ \t]*([^\r\n]*)\r?$", body or "")
    return values[0].strip() if len(values) == 1 and values[0].strip() else None


def receipt_time(value):
    if not isinstance(value, str):
        raise ValueError("receipt timestamp missing")
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        raise ValueError("receipt timestamp must include timezone")
    return stamp.astimezone(timezone.utc)


def receipt_json(raw):
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError("duplicate receipt JSON key")
            obj[key] = value
        return obj
    def invalid(_):
        raise ValueError("non-finite receipt JSON number")
    return json.loads(raw, object_pairs_hook=unique, parse_constant=invalid)


def receipt_positive(value):
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def receipt_path(value):
    return (isinstance(value, str) and bool(value) and not value.startswith("/")
            and not any(x in value for x in ("\\", "*", "?", "[", "\x00"))
            and all(part not in ("", ".", "..") for part in value.split("/")))


def receipt_contract_problems(item):
    """Validate the proof contract before reading product evidence."""
    if not isinstance(item, dict):
        return ["acceptance item must be an object"]
    problems = []
    if not re.fullmatch(r"AC-[0-9]{3,}", str(item.get("id", ""))):
        problems.append("invalid acceptance ID")
    kinds = item.get("evidence")
    if (not isinstance(kinds, list) or not kinds or any(k not in RECEIPT_KINDS for k in kinds)
            or len(kinds) != len(set(kinds)) or "ci" not in kinds):
        problems.append("invalid evidence kinds")
        kinds = []
    if "evidencePaths" in item:
        paths = item["evidencePaths"]
        if (not isinstance(paths, list) or not paths or len(paths) > 100
                or not all(receipt_path(p) for p in paths) or len(paths) != len(set(paths))):
            problems.append("evidencePaths must be unique literal repository paths")
    assertions = item.get("assertions", {})
    if not isinstance(assertions, dict):
        problems.append("assertions must map evidence kind to expected assertion IDs")
        assertions = {}
    for kind in kinds:
        values = assertions.get(kind)
        if (not isinstance(values, list) or not values or len(values) > 500
                or not all(isinstance(v, str) and v.strip() == v and 0 < len(v) <= 300 for v in values)
                or len(values) != len(set(values))):
            problems.append(f"{kind}: explicit unique assertion IDs required")
    return problems


class SourceVerifier:
    """Read-only source, tree and workflow evidence for one candidate."""
    def __init__(self, repo, candidate, api):
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
            raise ValueError("invalid source repository")
        if not RECEIPT_SHA.fullmatch(candidate or ""):
            raise ValueError("invalid source candidate SHA")
        self.repo, self.candidate, self.api = repo, candidate, api
        self.cache = {}

    def get(self, suffix):
        if suffix not in self.cache:
            self.cache[suffix] = self.api(f"repos/{self.repo}/{suffix}")
        value = self.cache[suffix]
        if not isinstance(value, dict):
            raise ValueError("receipt API object unavailable")
        return value

    def tree(self, sha):
        if not isinstance(sha, str) or not RECEIPT_SHA.fullmatch(sha):
            raise ValueError("invalid receipt source SHA")
        commit = self.get(f"git/commits/{sha}")
        tree = (commit.get("tree") or {}).get("sha")
        if commit.get("sha") != sha or not RECEIPT_SHA.fullmatch(tree or ""):
            raise ValueError("source tree identity unavailable")
        return tree

    def entry(self, tree, path):
        current = tree
        parts = path.split("/")
        for index, part in enumerate(parts):
            data = self.get(f"git/trees/{current}")
            if data.get("sha") != current or data.get("truncated") is not False:
                raise ValueError("source tree incomplete or mismatched")
            matches = [x for x in data.get("tree", []) if x.get("path") == part]
            if not matches:
                return None
            if len(matches) != 1:
                raise ValueError("ambiguous source tree entry")
            node = matches[0]
            if node.get("mode") in ("120000", "160000"):
                raise ValueError("evidence paths cannot hide symlinks/submodules")
            current = node.get("sha")
            if not RECEIPT_SHA.fullmatch(current or ""):
                raise ValueError("invalid source entry identity")
            if index == len(parts) - 1:
                return (node.get("mode"), node.get("type"), current)
            if node.get("type") != "tree":
                raise ValueError("non-directory evidence path parent")
        raise ValueError("invalid evidence path")

    def unchanged(self, source, source_tree, item):
        if self.tree(source) != source_tree:
            raise ValueError("receipt source tree mismatch")
        current_tree = self.tree(self.candidate)
        if source != self.candidate:
            comparison = self.get(f"compare/{source}...{self.candidate}")
            if comparison.get("status") not in ("ahead", "identical"):
                raise ValueError("receipt source is not an ancestor of candidate")
        paths = item.get("evidencePaths")
        if source_tree == current_tree:
            for path in paths or []:
                if self.entry(source_tree, path) is None:
                    raise ValueError(f"declared evidence path does not exist: {path}")
            return
        if not paths:
            raise ValueError("candidate tree changed; fresh evidence or reviewed evidencePaths required")
        for path in sorted(set(paths) | set(CONTROL_PATHS)):
            before, after = self.entry(source_tree, path), self.entry(current_tree, path)
            if before != after or (path in paths and before is None):
                raise ValueError(f"evidence invalidated by source change: {path}")


class ReceiptVerifier(SourceVerifier):
    def __init__(self, repo, candidate, policy, api, now=None):
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
            raise ValueError("invalid receipt repository")
        if not RECEIPT_SHA.fullmatch(candidate or ""):
            raise ValueError("invalid receipt candidate SHA")
        super().__init__(repo, candidate, api)
        self.policy = policy
        self.now = now or datetime.now(timezone.utc)
        self.valid_until = None
        if not isinstance(policy, dict) or type(policy.get("schemaVersion")) is not int or policy["schemaVersion"] != 1:
            raise ValueError("receipt policy schemaVersion must be 1")
        self.producers = policy.get("producers")
        if not isinstance(self.producers, dict) or not self.producers:
            raise ValueError("receipt policy needs reviewed dedicated App producers")
        age = policy.get("maxAgeDays")
        if not receipt_positive(age) or age > 365:
            raise ValueError("receipt policy maxAgeDays must be 1..365")
        self.max_age = timedelta(days=age)

    def verify(self, item, target, kind, link, bindings):
        producer = self.producers.get(kind)
        if not isinstance(producer, dict):
            raise ValueError(f"no reviewed producer for {kind}")
        app = producer.get("appId")
        if kind not in RECEIPT_KINDS or not receipt_positive(app) or app in SHARED_APPS or not producer.get("checkName"):
            raise ValueError("invalid dedicated evidence check configuration")
        match = re.fullmatch(
            rf"https://api[.]github[.]com/repos/{re.escape(self.repo)}/check-runs/([1-9][0-9]*)#(sha256:[0-9a-f]{{64}})",
            link or "", re.I)
        if not match:
            raise ValueError("same-repository check-run URL with exact sha256 receipt digest required")
        check = self.get(f"check-runs/{match.group(1)}")
        if (check.get("id") != int(match.group(1)) or (check.get("app") or {}).get("id") != app
                or check.get("name") != producer["checkName"] or check.get("status") != "completed"
                or check.get("conclusion") != "success"):
            raise ValueError("receipt check identity/publisher/result mismatch")
        raw = (check.get("output") or {}).get("text")
        if not isinstance(raw, str) or len(raw.encode("utf-8")) > 60000:
            raise ValueError("receipt JSON text missing or oversized")
        receipt = receipt_json(raw)
        if not isinstance(receipt, dict) or receipt_digest(receipt) != match.group(2).lower():
            raise ValueError("receipt digest changed or payload invalid")
        expected = {"schemaVersion": 1, "repository": self.repo, "acceptanceId": item["id"],
                    "kind": kind, "targetRelease": target, "scopeDigest": receipt_digest(item),
                    "policyDigest": receipt_digest(self.policy), "outcome": "pass"}
        if type(receipt.get("schemaVersion")) is not int or any(receipt.get(k) != value for k, value in expected.items()):
            raise ValueError("receipt scope/kind/policy/outcome mismatch")
        issued, expires = receipt_time(receipt.get("issuedAt")), receipt_time(receipt.get("expiresAt"))
        completed = receipt_time(check.get("completed_at"))
        if not (issued <= completed <= self.now < expires and timedelta(0) < expires - issued <= self.max_age):
            raise ValueError("receipt expired, future-dated or validity window invalid")
        self.valid_until = min(self.valid_until, expires) if self.valid_until else expires
        source = receipt.get("sourceSha")
        if check.get("head_sha") != source:
            raise ValueError("receipt check source mismatch")
        if source != bindings.get("mergedSha"):
            raise ValueError("typed receipt must bind the accepted merged SHA")
        self.unchanged(source, receipt.get("sourceTree"), item)
        if bindings.get("closedAt") and completed > bindings["closedAt"]:
            raise ValueError("evidence completed after owner closure")
        assertions = receipt.get("assertions")
        if not isinstance(assertions, list) or not assertions or any(
                not isinstance(x, dict) or x.get("outcome") != "pass" or not isinstance(x.get("id"), str)
                for x in assertions):
            raise ValueError("receipt needs actual passing assertion outcomes")
        ids = [x["id"] for x in assertions]
        if len(ids) != len(set(ids)) or not set(item["assertions"][kind]).issubset(ids):
            raise ValueError("receipt does not cover the declared assertions")
        mode = producer.get("mode")
        if mode == "manual" and kind != "ci":
            # Bind the original UAT record without following arbitrary URLs.
            if not RECEIPT_DIGEST.fullmatch(receipt.get("externalEvidenceDigest") or ""):
                raise ValueError("manual receipt needs immutable external evidence digest")
            return
        if mode not in ("actions", "actions-external"):
            raise ValueError("unsupported evidence producer mode")
        if mode == "actions-external":
            if kind != "ci" or not RECEIPT_DIGEST.fullmatch(receipt.get("externalEvidenceDigest") or ""):
                raise ValueError("actions-external CI receipt needs immutable external evidence digest")
        fields = ("runId", "runAttempt", "jobId") if mode == "actions-external" else (
            "runId", "runAttempt", "jobId", "artifactId")
        for field in fields:
            if not receipt_positive(receipt.get(field)):
                raise ValueError(f"invalid receipt {field}")
        run_id, attempt = receipt["runId"], receipt["runAttempt"]
        run = self.get(f"actions/runs/{run_id}/attempts/{attempt}")
        job = self.get(f"actions/jobs/{receipt['jobId']}")
        workflow = producer.get("workflow")
        if not isinstance(workflow, str) or not re.fullmatch(r"[.]github/workflows/[A-Za-z0-9._-]+[.]ya?ml", workflow):
            raise ValueError("invalid producer workflow path")
        if (run.get("id") != run_id or run.get("run_attempt") != attempt
                or (run.get("path") or "").split("@", 1)[0] != workflow
                or run.get("head_sha") != source or run.get("status") != "completed"
                or run.get("conclusion") != "success"
                or (run.get("repository") or {}).get("full_name") != self.repo
                or (run.get("head_repository") or {}).get("full_name") != self.repo):
            raise ValueError("receipt workflow/source/attempt/result mismatch")
        if (job.get("id") != receipt["jobId"] or job.get("run_id") != run_id
                or job.get("run_attempt") != attempt or job.get("head_sha") != source
                or job.get("name") != producer.get("job") or not producer.get("job")
                or job.get("status") != "completed" or job.get("conclusion") != "success"):
            raise ValueError("receipt job/source/attempt/result mismatch")
        if mode == "actions-external":
            if receipt_time(run.get("run_started_at")) > receipt_time(job.get("completed_at")) or receipt_time(job.get("completed_at")) > issued:
                raise ValueError("job/receipt chronology mismatch")
            return
        artifact = self.get(f"actions/artifacts/{receipt['artifactId']}")
        if (artifact.get("id") != receipt["artifactId"] or artifact.get("expired") is not False
                or not receipt_positive(artifact.get("size_in_bytes"))
                or not RECEIPT_DIGEST.fullmatch(receipt.get("artifactDigest") or "")
                or artifact.get("digest") != receipt["artifactDigest"]
                or (artifact.get("workflow_run") or {}).get("id") != run_id
                or (artifact.get("workflow_run") or {}).get("head_sha") != source
                or artifact.get("name") != f"kavosh-evidence-{run_id}-{attempt}-{kind}"):
            raise ValueError("receipt artifact missing/expired/mismatched")
        if not (receipt_time(run.get("run_started_at")) <= receipt_time(artifact.get("created_at"))
                <= receipt_time(job.get("completed_at")) <= issued):
            raise ValueError("artifact/job/receipt chronology mismatch")
        artifact_expiry = receipt_time(artifact.get("expires_at"))
        if artifact_expiry <= self.now:
            raise ValueError("receipt artifact expired")
        self.valid_until = min(self.valid_until, artifact_expiry)


def native_steps(item, kind):
    """Only explicit step mappings can use Actions in place of a custom result."""
    if kind == "ci":
        return []
    ids = (item.get("assertions") or {}).get(kind)
    if not isinstance(ids, list) or not ids or not all(
            isinstance(i, str) and i.startswith("step::") and i[6:].strip() for i in ids):
        return []
    return [i[6:] for i in ids]


def evidence_jobs(run, get):
    """Read all jobs of this attempt, never a successful job from an earlier run."""
    run_id, attempt = run.get("id"), run.get("run_attempt")
    if not receipt_positive(run_id) or not receipt_positive(attempt):
        raise ValueError("invalid run or attempt")
    rows = []
    for page in range(1, 11):
        data = get(f"actions/runs/{run_id}/attempts/{attempt}/jobs?per_page=100&page={page}")
        batch = data.get("jobs") if isinstance(data, dict) else None
        if not isinstance(batch, list) or not all(isinstance(j, dict) for j in batch):
            raise ValueError("incomplete job list")
        rows.extend(batch)
        if len(batch) < 100:
            if data.get("total_count", len(rows)) != len(rows):
                raise ValueError("incomplete job list")
            break
    else:
        raise ValueError("incomplete job list")
    matches = [job for job in rows if job.get("name") == "required"]
    if len(matches) != 1:
        raise ValueError("expected one required job")
    job = matches[0]
    if (job.get("run_id") != run_id or job.get("run_attempt") != attempt
            or job.get("head_sha") != run.get("head_sha") or job.get("status") != "completed"
            or job.get("conclusion") != "success"):
        raise ValueError("required job did not succeed on this source and attempt")
    return job, rows


def verify_steps(run, jobs, names, closed=None):
    for name in names:
        matches = [(job, step) for job in jobs for step in (job.get("steps") or [])
                   if isinstance(step, dict) and step.get("name") == name]
        if len(matches) != 1 or name in ("Set up job", "Complete job") or name.startswith("Post "):
            raise ValueError("expected a unique named test step in this CI attempt")
        job, step = matches[0]
        if (job.get("run_id") != run["id"] or job.get("run_attempt") != run["run_attempt"]
                or job.get("head_sha") != run.get("head_sha") or job.get("status") != "completed"
                or job.get("conclusion") != "success" or step.get("status") != "completed"
                or step.get("conclusion") != "success"):
            raise ValueError("test step and job must succeed on this source and attempt")
        if closed and receipt_time(job.get("completed_at")) > closed:
            raise ValueError("test job completed after owner closure")


def owner_closed(issue, owner):
    actor = issue.get("closed_by") or {}
    return (issue.get("state") == "closed" and "pull_request" not in issue
            and issue.get("state_reason") in (None, "completed")
            and isinstance(actor, dict) and actor.get("type") == "User"
            and str(actor.get("login", "")).casefold() == owner.casefold())


def receipt_scope_report(repo, candidate, manifest, scope, api, now=None):
    """One evidence contract for Health and Release. No scope API calls in ordinary projects."""
    result = {"verified": [], "deferred": [], "problems": []}
    if (manifest.get("acceptance") or {}).get("mode") != "continuous":
        return result
    problems = result["problems"]
    try:
        source = SourceVerifier(repo, candidate, api)

        def snapshot(path):
            return source.get(path.removeprefix(f"repos/{repo}/"))

        if (_json_file(repo, "kavosh.project.json", candidate, snapshot) != manifest
                or _json_file(repo, "acceptance/scope.json", candidate, snapshot) != scope):
            raise ValueError("acceptance contract changed during snapshot; refresh exact candidate")
        profile = (manifest.get("acceptance") or {}).get("assurance")
        if profile not in (None, "attested", "risk-based"):
            raise ValueError("invalid legacy acceptance setting")
        if type(scope.get("schemaVersion")) is not int or scope["schemaVersion"] != 1:
            raise ValueError("invalid release scope version")
        target = scope.get("targetRelease")
        source_problems = acceptance_source_reasons(repo, candidate, snapshot)
        problems.extend(source_problems)
        verifier = None
        seen = set()
        for item in scope.get("items") or []:
            bad = receipt_contract_problems(item)
            if bad:
                problems.append("receipt contract: " + "; ".join(bad))
                continue
            aid = item["id"]
            deferred = bool(item.get("deferredTo"))
            number = item.get("deferIssue" if deferred else "issue")
            owner = item.get("owner")
            if not receipt_positive(number) or not isinstance(owner, str) or not owner or number in seen:
                problems.append(f"{aid}: invalid or reused Issue/owner")
                continue
            seen.add(number)
            issue = source.get(f"issues/{number}")
            if not owner_closed(issue, owner):
                problems.append(f"{aid}: expected the scoped owner to complete the Issue")
                continue
            if deferred:
                if not source_problems:
                    result["deferred"].append(aid)
                continue
            body = issue.get("body") or ""
            merged = receipt_marker(body, "Acceptance-Merged-SHA")
            link = ACCEPTANCE_RUN_URL.fullmatch(receipt_marker(body, "Acceptance-Evidence-Run") or "")
            if not merged or not RECEIPT_SHA.fullmatch(merged) or not link or link.group(1).lower() != repo.lower():
                continue  # Reported by acceptance_source_reasons.
            before = len(problems)
            try:
                closed = receipt_time(issue.get("closed_at"))
                source.unchanged(merged, source.tree(merged), item)
                run = source.get(f"actions/runs/{link.group(2)}")
                job, jobs = evidence_jobs(run, source.get)
                if receipt_time(job.get("completed_at")) > closed:
                    raise ValueError("required job completed after owner closure")
            except (ValueError, RuntimeError, OSError, KeyError, TypeError) as exc:
                detail = str(exc) if isinstance(exc, ValueError) else type(exc).__name__
                problems.append(f"{aid}: native source invalid: {detail}")
                continue
            for kind in item["evidence"]:
                try:
                    if kind == "ci" and item["assertions"][kind] == ["repository::required"]:
                        continue
                    steps = native_steps(item, kind)
                    if steps:
                        verify_steps(run, jobs, steps, closed)
                        continue
                    if verifier is None:
                        policy = _json_file(repo, RECEIPT_POLICY, candidate, snapshot)
                        verifier = ReceiptVerifier(repo, candidate, policy, api, now)
                    verifier.verify(item, target, kind, receipt_marker(body, RECEIPT_MARKERS[kind]),
                                    {"mergedSha": merged, "closedAt": closed})
                except (ValueError, TypeError, KeyError, AttributeError, RuntimeError, OSError) as exc:
                    detail = str(exc) if isinstance(exc, ValueError) else type(exc).__name__
                    problems.append(f"{aid}/{kind}: {detail}")
            if len(problems) == before and not source_problems:
                result["verified"].append(aid)
        if verifier and verifier.valid_until and verifier.valid_until <= (now or datetime.now(timezone.utc)):
            result["verified"], result["deferred"] = [], []
            problems.append("receipt expired during verification")
    except (ValueError, TypeError, KeyError, AttributeError, RuntimeError, OSError) as exc:
        detail = str(exc) if isinstance(exc, ValueError) else type(exc).__name__
        problems.append("receipt verification unavailable: " + detail)
    return result
