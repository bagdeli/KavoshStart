# Release scope and evidence

Use this folder only for `acceptance.mode=continuous`. Default projects use `none`.
The same owner decides acceptance at every risk level. Keep status in GitHub.

## Use existing Actions results

List the release target and nonempty items in `scope.json`. Include CI for every item and a real test for high or critical risk.
For example, select a step already exercising the integration in the declared CI workflow.

```json
{"schemaVersion":1,"targetRelease":"v1.0.0","items":[{
  "id":"AC-001","issue":12,"owner":"example-owner","risk":"high",
  "evidence":["ci","test"],
  "assertions":{"ci":["repository::required"],"test":["step::Integration"]}
}]}
```

The required job must succeed on the current attempt. Each `step::` name must match a unique completed, successful step on the same workflow run and source. Map only checks that actually exercise the named behavior. No policy file is needed for these mappings.

In the canonical Issue include `Accepted-By: @example-owner`, `Acceptance-Merged-SHA` and `Acceptance-Evidence-Run` with the exact same-repository CI run URL. The item owner closes the Issue as completed after the evidence is ready. Squash evidence from the PR head also needs `Acceptance-Evidence-PR` and an identical Git tree. Preserve the source and dependency checks below.

For a real deferral, set `deferredTo` and `deferIssue` in scope. The owner closes that Issue with matching `Defer-Approved-By: @example-owner` and `Defer-To: v1.1.0` for a future target. Report the item as deferred.

## Optional Test staging

An owner may opt into the guarded REL-7 Test staging path by declaring
`release.testStaging` in the exact main manifest. Presence activates the guard;
there is no dispatch input that can disable it. The caller must be the exact
workflow declared by the manifest, and the live dispatch actor and
`triggering_actor` must both match the manifest owner. The target is fixed to
Test. Prerequisites refer to existing scope assertions, for example:

The supported profile also requires `acceptance.mode=continuous`,
`release.strategy=release-please`, and a Test-capable server deployment with
`deploy.method` set to `pull-build` or `pull-image`. Other profiles fail as
`NOT_SUPPORTED`; custom adapters are not implicitly covered.

To opt in, change the caller's reusable workflow reference to
`kavosh-test-staging.yml` and grant that caller `actions: read` and `issues: read`
alongside its existing `contents: write` and `checks: read`. The default
`kavosh-rc.yml` keeps its original permission contract and rejects a manifest
that opts into staging; the Test-staging wrapper requires the manifest opt-in.
This is an explicit caller change, not a default scaffold change.
Update the existing dispatchable `.github/workflows/rc.yml` in the same reviewed
opt-in change. Preserve its `workflow_dispatch` inputs and job `with` arguments;
the fragment below shows only the permissions and reusable-reference changes.
Replace `<reviewed-ref>` with an exact released version before consumption.

```yaml
permissions:
  contents: write
  checks: read
  actions: read
  issues: read

jobs:
  rc:
    uses: bagdeli/KavoshStart/.github/workflows/kavosh-test-staging.yml@<reviewed-ref>
```

```json
{
  "release": {
    "strategy": "release-please",
    "testStaging": {
      "schemaVersion": 1,
      "target": "test",
      "callerWorkflow": ".github/workflows/rc.yml",
      "prerequisites": {
        "full": {"acceptanceId": "AC-001", "assertion": "runtime::staging-readiness"},
        "originals": {"acceptanceId": "AC-001", "assertion": "runtime::staging-readiness"},
        "recovery": {"acceptanceId": "AC-001", "assertion": "runtime::staging-readiness"},
        "capacity": {"acceptanceId": "AC-001", "assertion": "runtime::staging-readiness"}
      }
    }
  }
}
```

Each referenced assertion must be declared under that item's `assertions.test`
in `acceptance/scope.json`, and its actual test contract must check each mapped
prerequisite. For each scope item verify all
declared test/security/migration checks against the exact staging SHA. Staging uses
`Staging-Merged-SHA` and `Staging-CI-Run`. Use the same step names, or for custom
evidence use `Staging-Test-Evidence`, `Staging-Security-Evidence` and
`Staging-Migration-Evidence` as applicable. Staging rejects deferred scope items.
Issues may remain open until final product and UI verification.

## Custom technical results only

For assertion IDs outside the native mappings, configure the corresponding
`ci`, `test`, `ui`, `security` or `migration` producer under `producers` in
`security/receipt-policy.json` with schemaVersion 1 and maxAgeDays from 1 to 365.

- `appId`: the real dedicated GitHub App's numeric ID, never a user ID;
- `checkName`: the exact check name published by that App;
- `mode`: `actions`, `actions-external` or `manual`;
- `workflow` and `job`: exact repository workflow path and native job name for
  `actions` and `actions-external`; `ci` always requires native successful CI.

The optional `actions-external` mode is CI-only. It keeps the same dedicated-App,
exact workflow/run/attempt/job/source/status and chronology checks as `actions`,
but replaces the Actions artifact lookup with a required immutable
`externalEvidenceDigest`. The configured App must itself inspect the exact
source run and attest that required artifacts and original evidence were kept
under owner-held custody and passed readback. The verifier does not fetch a supplied
URL. A single configured publisher can supply all technical results.

## Scope assertions and reuse

Every item declares `assertions`, mapping each required evidence kind to a
nonempty list of exact assertion IDs. These are **expected** checks, not results.
Example shape (replace with real product acceptance criteria):

```json
{
  "id": "AC-001", "issue": 123, "owner": "github-login",
  "risk": "high", "evidence": ["ci", "test"],
  "assertions": {
    "ci": ["repository::required"],
    "test": ["document::reject-cross-tenant-read"]
  }
}
```

The conservative reuse default requires identical complete Git trees. Optional
`evidencePaths` lists literal existing files/directories and their transitive
inputs; no globs or parent traversal. Review dependencies, lockfiles, schemas,
fixtures, config and external-input validity. Changes to these paths, or to the
manifest, `acceptance`, `.github`, `.gitattributes` or `.gitmodules`, invalidate
old receipts. Missing/truncated tree metadata fails closed. A path declaration
is a reviewed dependency contract, not automatic dependency discovery.

## Receipt and marker format

Only custom evidence uses `Acceptance-CI-Receipt`, `Acceptance-Test-Evidence`,
`Acceptance-UI-Evidence`, `Acceptance-Security-Evidence` or `Acceptance-Migration-Evidence`
as applicable. Each link has this format:

```text
https://api.github.com/repos/OWNER/REPO/check-runs/ID#sha256:HEX
```

`HEX` hashes the canonical JSON object in the App check's `output.text` using
`json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False,
allow_nan=False).encode('utf-8')`. It is not a hash of Markdown or a URL.
Use `tooling/src/receipts.py::receipt_digest` rather than reimplementing this.
Duplicate JSON keys/markers, malformed links, shared publishers and missing,
changed, failed, expired or deleted receipts are not accepted. Canonicalization
allows harmless JSON whitespace, not content changes. A check ID alone is mutable;
the pinned digest binds its content.

The JSON object has these required fields:

```text
schemaVersion: 1
repository: exact owner/repo
acceptanceId: AC-NNN
kind: ci | test | ui | security | migration
targetRelease: same release as scope
scopeDigest: receipt_digest(the entire scope item)
policyDigest: receipt_digest(the complete receipt policy)
sourceSha: accepted merged commit (40 hex)
sourceTree: exact Git tree (40 hex)
issuedAt: timezone-aware ISO timestamp
expiresAt: timezone-aware ISO timestamp, within policy maxAgeDays
outcome: pass
```

The check's `head_sha`, publisher, name, success and completion time must match.
Evidence receipts bind the accepted merged SHA; base CI separately supports the
explicit verified PR-head/squash bridge. Do not relabel pre-merge evidence as
post-merge typed evidence. Reuse requires an unchanged source as described above.

### Automated evidence

Also include `assertions: [{"id": "exact-assertion-id", "outcome": "pass"}, ...]`
covering all required IDs; duplicates and non-passing results are rejected.
Include positive integers `runId`, `runAttempt`, `jobId`, `artifactId`, and
`artifactDigest` in `sha256:HEX` format. The gate reads GitHub metadata to verify
same repository/source, exact approved workflow/job/attempt, success, digest,
non-expiry, and artifact -> job -> receipt chronology.

The retained artifact name is exactly
`kavosh-evidence-RUNID-ATTEMPT-KIND`. The publisher must inspect the actual artifact
bytes and assertion outcomes before publishing. The gate confirms the retained
artifact identity/digest; it does not redownload arbitrary artifacts from Issues.
`tooling/junit_receipt.py` is an offline JUnit assertion adapter, not a publisher
or approval tool. Empty reports, contradictory counters and ambiguous duplicate
IDs fail; failed/skipped assertions never become passing ones.

### Manual/external evidence

A `manual` producer includes the same scope/source/assertion fields and
`externalEvidenceDigest: sha256:HEX`. Its trusted App certifies the underlying
external evidence and retention, without exposing private UAT material or asking
the gate to fetch arbitrary URLs. The App, not an editable `Accepted-By` line,
is the trust boundary. CI cannot use this manual adapter.

## Reference evidence-publisher integration

`tooling/artifact_receipt.py` closes the automated artifact-to-receipt path. Use
it only in the evidence service, not product CI. The
service supplies an authenticated GitHub JSON API, a bounded artifact downloader,
and a **reviewed policy digest pinned outside the product repository**. Taking
that digest from an untrusted request would let the product admit its own policy.
An `actions` producer also configures `reportPath`, the exact relative JUnit file
inside the artifact ZIP. This is a reviewed producer input, not a caller-selected
file that can hide the failing report.

`prepare_evidence` reads the exact source's manifest/scope/policy, verifies that
source is integrated into main, checks run/job/artifact provenance with the shared
verifier, verifies the downloaded ZIP's SHA-256, and derives actual outcomes from
its policy-selected JUnit member. ZIP paths, duplicates, links, encryption,
expanded size and member count are bounded; no archive entry is extracted or
executed. A failed/skipped assertion, missing expected ID or unrelated successful
report cannot produce a success request. Preparation is read-only and its output
is **unpublished**, not accepted evidence.

`publish_evidence` additionally performs exactly one `POST /check-runs`, then
reads back and verifies the actual publisher, source, digest and evidence through
the shared verifier. It returns the digest-bound marker only after that readback.
It does not update Issues, branches, tags, releases or acceptance decisions. An
ambiguous network write is not blindly retried: reconcile the already-created
check first. A wrong publisher or failed readback never returns a trusted marker.

The service's downloader receives only `(repo, artifact_id, max_bytes)`, never an
Issue URL. It must use GitHub's artifact download endpoint, bound streaming bytes,
validate HTTPS storage redirects, and **not forward GitHub credentials to a
storage redirect**. Authentication, transport, installation and secret custody
remain responsibilities of the admitted service. This adapter does not silently
install a service or change product repositories.
