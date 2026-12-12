# Direct upgrade compatibility for KavoshStart versioned majors

This guide does not announce a new release. The target must be an **actually published exact stable** `vX.Y.Z` tag. Older pinned consumers remain unchanged until their own authorized PR. Direct major upgrades are possible without installing each intermediate version, but all applicable **breaking contracts** must be reviewed.

## One bounded consumer-owned migration PR

1. Read the real default branch's `kavosh.project.json`, `AGENTS.md`, CI/release callers, required check names, accepted ADRs and runtime. If no manifest exists on main, use **ADOPT**, not UPGRADE. A Draft or Issue is not live adoption.
2. Compare the existing tag with the published target using `CHANGELOG.md`, versioned schema and major migration guides. List affected contracts, source/runner trust, exact pins, custom tool adapters, provider ownership and relevant release/acceptance outcomes. Do **not** restart all historical requirements.
3. Confirm real runner labels and the actual owner-accepted CI-2 least-privileged trust controls on the existing host: repository/workload scoping, restricted account, file/socket/credential separation, network boundary, untrusted-code policy. Existing correctly controlled self-hosted is allowed. No two disposable VMs, JIT registration or new server is a blanket requirement. Starting with `v7.1.0`, the **optional** `ci.runnerJobLabels` mapping permits individually scoped job selectors; older pins and consumers without this field keep their default runner choice. This never dispatches a private hosted job, grants credentials or adds a runner. A firewall alone is not local host isolation.
4. Change the manifest tag, **all pinned reusable workflow references** and only the affected consumer-owned template/configuration/command adapters together. Preserve least privilege, exact jobs/contexts, required `enforce:true`, release identity and no unauthorized private-hosted fallback. `scaffold.py --adopt` prepares reviewable `*.kavosh-new` files, never silently overrides.
5. **For the published v8.0.0-and-later solo-owner acceptance policy**, select `acceptance.mode=none` for owner-operated T2 unless the owner explicitly opts into continuous. Optional continuous requires an explicit assurance choice and real attestors for its high/specialist items; old attested projects are not silently converted. Existing older pins continue to use **their own published** acceptance contracts. Reuse actual source-bound outcomes without duplicating upstream tests; narrow or retire stale criteria only by a recorded owner decision.
6. Verify **changed** manifest/schema/caller/runner/acceptance contracts plus existing semantic check/required CI on exact source. Additional specialist, performance, UI and destructive tests only when their changed risk/integration/release boundary warrants it. Static green cannot prove physical runner isolation, customer Production or a human consent decision.
7. High-risk merge requires its own owner authorization for exact current head and normal green gates. Consumer release/Production are separate actions. In **private** GitHub, paid or metered service use including included GitHub-hosted minutes needs prior explicit **designated human billing owner** authorization for the exact action; another admin, AI or remaining quota never approves it.

## Starting-version review

| Existing pin | Material forward changes to reconcile | Do not automatically require |
| --- | --- | --- |
| **v1.x** | v2 change risk/approval/command contract replaces universal PR-size gates; v2.1 capabilities and rule registry; then later major contracts. | New tests per historical requirement, a replacement of still-functional product architecture. |
| **v2.x** | v3 continuous T2 source-bound receipt/decision integrity, v2.1 capability profiles, then v4–v6. | Fake attestors/receipts or re-certifying every upstream internal method. |
| **v3.x** | v4 optional `acceptance.assurance=risk-based`, strict default `attested`, real source-bound UI review; then v5–v6. | Silent waiver of high/critical specialist evidence or claiming screenshots as independent human approval. |
| **v4.x** | **Direct v4→v7 after the v7 tag actually exists:** reconcile v5's provider-neutral exact `ui.designSystem`/legitimate `ui.exceptionADR`, v6's restored private self-hosted/real labels/ADR and owner-scoped private-hosted consent, and v7's source-owned quality/privacy/optional migration preflight. Apply the combined schema and **all reusable caller tag pins atomically in one owner-reviewed consumer PR**. | Do not operationally install v5 or v6 first, replace a valid runner, dispatch any private hosted job, grant access, reopen old acceptance rows or authorize release merely to pass an intermediate version. |
| **v5.x** | v6 allows appropriately isolated private Self-hosted GitHub Actions again; check `ci.runner`, actual labels/ADR, nested caller selection and explicit private-hosted consent. | Provisioning new runners or enabling private hosted minutes automatically. |
| **v6.x** | Future **published** source-owned requirement/retirement guidance and flexible real self-hosted labels/owner-only metered consent; read that release's precise notes. | Retroactive invalidation of current pins, global specialist suites, more VMs or a second acceptance ledger. |
| **v7.x** | The solo-owner acceptance default was published in **v8.0.0**; review its owner/team intake decisions and the selected acceptance/reviewer profile. Without a dedicated team choice, T2 can select `mode=none` without Apps. Verify unchanged CI/trust/legal duties on the project's actual risk. | Automatically downgrading a previously accepted attested contract, appointing a second reviewer, creating two Apps, a second host/VM, or hiring counsel. |
| **v8.x** | Review v9 owner-operated defaults and any opted-in team process, then the v10 intake boundary below. | Enabling a formal team process by default. |
| **v9.x** | v10 changes NEW project intake only for primary stack selection (SRC-8). Review any scripts that create repositories. | Converting existing projects to .NET or obtaining retroactive approval. |

## v10 agent-led delivery

Omit the obsolete `review.independentHumanReview` flag. Both legacy boolean values are accepted and ignored.
No reviewer or AI-review workflow is included. Check any separately installed rulesets and local reviewer
workflows during authorized adoption. Do not silently override external obligations. Keep required CI,
source checks and real owner permissions. A cited visual Actions comparison is verified on the exact head.
Routine technical decisions are delegated to the agent in all tiers.

## v10 intake migration

For NEW projects, evaluate a supported .NET LTS first. Put the primary language and framework first,
including `dotnet` for CLI and library projects. For a different primary stack, provide the reviewed
[management decision](../../intake/STACK-DECISION.md) in the target before running scaffold, including dry runs.
Do not reorder an existing stack merely to pass validation. For ADOPT and UPGRADE, preserve the
approved existing technology and review only actual changes. No workflow job or input is renamed.
For both NEW and ADOPT, reconcile missing derivable capabilities before generation. Existing pinned
callers continue using their published contract until an authorized upgrade.

## GitHub Free private branches: real protection versus compensating review

If the selected private-repository plan does not provide enforceable GitHub branch protection or required-check rulesets, **do not require buying a paid plan as a universal prerequisite for a source/CI migration**, and do not misreport `main.protected=false` as protected. Keep existing exact-head owner-reviewed squash procedure, least-privilege credentials/local preventive hooks, actual required green checks **before** merge and post-merge `main-guard`/release checks as bounded compensating controls. These are **process/detective controls, not the technical equivalent of GitHub-enforced branch protection**. The human owner records the actual residual risk and whether the specific repository/threat model permits that temporary profile; a high-consequence release/trust boundary may need stronger independent controls, explicit deferral or an authorized plan change. Never manufacture required-check contexts, turn post-merge detection into pre-merge authorization, or spend on an upgrade without the owner's separate consent.

## Minimal evidence matrix

| Changed boundary | Right-sized proof |
| --- | --- |
| Documentation/agent instructions | Current approved contract/source and targeted doc/agent checks, not runtime revalidation. |
| Manifest, CI adapter, runner | Schema/governance, exact pinned caller/job/runs-on, actual runner configuration and bounded operational check **when trust changes**. |
| Upstream package/design-system | Exact version, compatibility and real consumer integration; not upstream's entire suite again. |
| User journey, role/tenant/financial behavior | Focused observed behavior and negative authorization/data checks at affected boundary. |
| Migration/release/environment | For a genuine product migration only, compare the **actual migration head from candidate source** to the applied revision after real migration where applicable; multiple source heads, malformed/empty output or mismatch is a blocker. Use native tooling and the optional stdlib helper; this is not universal on no-DB projects. Require real source-bound rollback, artifact and environment identity where affected; no inferred Production access. |

**Stop rules:** Do not fabricate PASS, remove an effective safety obligation without scoped owner decision, bypass an actually red required check, auto-upgrade another repository, publish a planned tag, grant secrets, create new infrastructure or dispatch paid private GitHub capacity. Historical [v5](v5-provider-neutral-and-hosted-only.md) and [v6](v6-private-runner-choice.md) migrations are provenance and context; new unreleased process changes still require their own **published tag**.

Formal `review.teamProcess` and the balanced owner-operated process were published in **v9.0.0** (and retained in v9.0.1). They apply only after an explicitly selected upgrade to an actual published exact v9+ pin. v8.0.0's owner-operated acceptance defaults alone do not activate the separate v9 PR-process fast path.
