# START.md — agent protocol

You are an AI agent asked to create, adopt or maintain a Kavosh project "using KavoshStart".
Follow this protocol exactly. Rules are referenced by ID (e.g. `BR-1`); their canonical list is
[`standard/RULES.md`](standard/RULES.md). When this file and a rule disagree, the rule wins — report the conflict.

## Public/private boundary before every upstream write

KavoshStart is public: its files, issues, PR/review/comments, release notes, commits, logs and artifacts must contain **zero private consumer facts or identifying/indirect references**. Never copy the origin of a private project observation into an upstream bug explanation, sample, test fixture, error log or agent prompt. Abstract to a technology-neutral invariant and synthetic versioned example **before creating** any public GitHub object. Consumer-specific root causes, decisions and evidence stay inside the affected private repository or private communication. Locally preflight the exact public text with the checked-in `scripts/public_source_guard.py --stdin` when it helps; this does not replace human semantic review, does not check older history and never proves comprehensive non-disclosure. A public CI failure cannot undo an already submitted public leak. Do not construct a public private-name denylist.

## Network transfer failure — per-project operator escalation

For a download or upload that fails repeatedly (normally no more than three bounded attempts for transient errors), **stop retrying that endpoint** and report the exact blocker to the owner. Do not silently introduce a relay, proxy, alternate registry, paid service, DNS override, TLS bypass, credential, or global infrastructure task. If the URL was never attempted, do not invent an outage.

Give a compact, operator-actionable report from the **environment where the transfer failed**:
- operation (download/upload), requested artifact and source environment, sanitized URL (`scheme://host[:port]/safe-path`, **without userinfo, query, fragment, signed tokens or secrets**), hostname/DNS name, port;
- the IP addresses resolved **from that environment** (IPv4/IPv6, with observation time/source), or exactly `IP unknown — DNS resolution failed/not checked`; never guess an IP or reuse one from another environment;
- observed failure category (DNS, timeout, TCP/TLS, HTTP status, authorization, rate limit, missing artifact), failed attempt count, and whether the failure is transient or reproducible;
- the smallest unblock request (host/domain/IP/port/protocol), distinguishing a routing/firewall failure from HTTP 401/403/404, expired token or certificate errors. CDN IPs can change; prefer domain-level diagnosis when appropriate.

Use existing logs or `python3 <KavoshStart>/scripts/network_failure_report.py --url 'https://host.example/' --operation download|upload --attempts N --reason <code>` **locally** for safe DNS/IP observations. **Sanitize URL before putting it in a command or log** (raw signed links may leak through process arguments or shell history); this optional read-only helper performs name resolution only, without download, upload or persistent state. Never paste signed URLs, headers, access tokens or private environment endpoints into public KavoshStart Issues/PRs. For private projects, report only in their private conversation/repository. A response from the owner that changes connectivity authorizes only the named unblock action, not a new platform dependency.

## §0 Session bootstrap — every conversation/session

Before choosing NEW / ADOPT / UPGRADE / WORK:
1. Verify the exact repository, default branch, workspace/remote when available, approved environments and task scope. Never infer authority from access.
2. Read the project's root `AGENTS.md`, `kavosh.project.json`, `PROJECT.md` architecture decisions (especially G6: **how much of the delivered service the project actually owns**), and the selected Issue/Spec/plan if one exists. Distinguish unchanged native/vendor services, configured or themed surfaces, and product-owned extensions/integration/state writers **before** interpreting Tier/Capabilities as test obligations. Reuse settled scope; ask again only for a missing or materially changed decision. Treat old reports as provenance, not live status.
3. For a consumer project, verify its exact pinned `kavoshStart: vX.Y.Z` and work against **that** version's contract. Compare with the latest published stable release only for NEW, ADOPT, UPGRADE, an explicitly requested freshness audit, or a specific applicable security/compatibility issue. Routine WORK does not need a fresh release query. The reserved value `self` belongs only to the exact `bagdeli/KavoshStart` repository; it is never a reusable workflow ref.
4. A newer KavoshStart release is **advisory**, not a prerequisite for unrelated product work. When an upgrade or relevant defect actually requires it, read only the affected CHANGELOG delta; never create a defer Issue/form just because a tag changed, silently upgrade, or repeat the same release check every session.
5. A T2 project may be **owner-operated** with `acceptance.mode=none`. The agent chooses routine implementation, tests, sequencing and integration within scope, even on large projects. Reuse scoped owner decisions for sensitive actions. `adoptionPhase: true` remains invalid; no report-only bypass.
6. Refresh only the moving facts needed for the task: current `main`, related open PRs/checks/releases and, when runtime behavior matters, exact deployed version/SHA/schema/health. Do not turn routine continuation into an unrelated full audit.
7. Choose the mode below and complete one coherent packet. A genuine hotfix may proceed with an owner-approved bounded standard-upgrade defer, recorded in GitHub with its expiry/review trigger.

Pick the mode:

| Mode | Trigger | Go to |
|---|---|---|
| **NEW** | "build / create project X" | §1 |
| **ADOPT** | "bring existing repo X under KavoshStart" | §2 |
| **UPGRADE** | "update X to KavoshStart vN / its selected design-system package" | §3 |
| **WORK** | "implement or maintain X" (with an existing Issue when applicable) | §4 |

Apply only steps relevant to this task and the selected project profile. Do not turn team-only conventions, optional Apps, extra hosts or forms into a blocker. Never invent a material owner decision; reuse settled answers and ask only what truly matters.

---

## §1 NEW project

### Step 1 — Intake

**F1 comes first (SRC-8).** Evaluate supported .NET LTS first, with C# as the suggested language for the primary
implementation. Confirm the choice before designing the repository. Record the
primary language and framework first in their respective stack lists. Secondary
tooling and browser languages do not change that decision. If .NET is infeasible,
document why and obtain management approval for the specific alternative before
NEW scaffolding or dependent implementation. See [the decision record](intake/STACK-DECISION.md).
Record the supported LTS choice in PROJECT.md if .NET is selected. Verify the actual SDK and
project build/tests in the consumer. Stack names alone do not prove support or build readiness.
The agent verifies the alternative decision at its source. The authorized owner can make that single management decision. Never self-approve or use ADOPT to bypass this check.
For an existing repository, keep its approved stack unless a change is authorized.

1. Read [`intake/QUESTIONNAIRE.md`](intake/QUESTIONNAIRE.md).
2. Reuse explicit project answers and approved applicable defaults from their recorded source. Review A–F facts
   and G1–G10 architecture decisions (including explicit YES/NO G10 on optional GitHub-side main protection), including product licensing, for every new project. Ask only missing
   decisions in one grouped Persian message. Suggestions are not accepted defaults; internal use does not
   imply no licensing, no login or unrestricted data access.
3. Decide applicability first: selected, explicitly not-needed, or inherited from an approved reference.
   Keep unresolved questions in the selected Issue/Spec with the owner and dependent work. Block only
   dependent implementation; unrelated authorized work may continue. Do not claim architecture completion
   while shaping decisions are unresolved. Required identity/scaffold inputs must be known before scaffolding.

For G2, apply [SEC-6](standard/08-security.md#login-policy) within the existing decision. Skip identity infrastructure without human login. Reuse an appropriate existing provider. Default new local web accounts to ASP.NET Core Identity. Always ask the owner at setup whether to enable MFA separately for ordinary and privileged users, including T2. Record explicit yes/no answers and the chosen method in G2. Never infer a decision from tier or silence. Leave unanswered choices open and defer dependent login work. Recommend MFA for administrators and high-risk actions. Preserve existing mandates and provider requirements. TOTP enrollment and replacement require a locally generated, scannable QR code and confirmation of the first code. Verify the affected product boundary. Upgrading alone does not migrate accounts.

### Evidence ownership before defining tests

At G6/G9 first distinguish the **extent of service delivered by the project's own code** from a maintained native/vendor platform and from configuration/Theme/adapter work. Then decide whether each proposed requirement is a unique product need, a real consumer integration, or an inherited versioned native/upstream guarantee. Project Tier or platform capabilities describe risk context, **not ownership of every vendor internal or a blanket requirement for vendor regression suites**. For new or materially changed criteria/tests note source/version, owning boundary, reason, smallest impacted verification and the appropriate lifecycle moment in the existing Issue/Spec/PR; create no parallel evidence register or duplicate upstream suite. Revisit stale requirements as keep/narrow/merge/retire where owner/risk/source justify it. Changed product integration, security, durable data, failed required checks and actual release/rollback boundaries keep their applicable tests; skipping one is never PASS.

### Step 2 — Classify
1. Apply [`intake/CLASSIFICATION.md`](intake/CLASSIFICATION.md) mechanically to get **Tier** (T0/T1/T2),
   **Runtime** (none/static/server/desktop), and the minimum derivable **Capabilities**. Show the owner which facts triggered the Tier/Runtime and which capabilities were derived; ask only for additional non-derivable capabilities such as infrastructure/control-plane.
2. Explain the runner and cost boundary: in private, an existing
   **self-hosted runner on an existing accepted, least-privileged host** registered in GitHub Actions may
   be chosen without a second machine or mandatory trust ADR, and without an extra custom label for a private owner-operated TEST runner. Native `self-hosted/linux/x64` labels can suffice when they actually route to the intended repo-scoped Runner. Avoid giving untrusted code access to real secrets, writable main/release credentials or Production (CI-2).
   Private **GitHub-hosted** runs require **explicit prior authorization** from the
   designated human billing owner (the person who issued the policy; not another admin or agent)
   for each exact workflow/PR/ref/head SHA, even within included free minutes.
   No reply means no hosted dispatch; other metered GitHub features in private also require
   the same person's scoped prior consent (ADR-0019).
   Public standard GitHub-hosted minutes are free under current GitHub rules;
   larger runners and storage have separate terms. T1/static may select 'none'.
   Before selecting any material third-party component, apply `standard/15-third-party-components.md`.
   Record risk-sized licence, distribution, security and total-ownership-cost decisions in the consumer project.
3. The owner confirms or overrides. An override is recorded later as an ADR in the new repo.

Resolve [C4](intake/QUESTIONNAIRE.md#c4) with the same intake response. Prefer Microsoft SQL Server
whenever a new project needs a database. Propose the newest compatible supported GA release and
one edition based on tier, expected workload, availability and cost. Ask the owner in Persian to
choose Express, Standard or Enterprise and flag any version constraint. Reuse an explicit choice.
Never infer consent from the tier or the example. Skip edition selection for other engines or no database.

### Step 3 — Manifest
1. Write `kavosh.project.json` conforming to [`intake/kavosh.project.schema.json`](intake/kavosh.project.schema.json).
   For NEW with `stack.database: "sqlserver"`, record the owner's target in `stack.sqlServer` (edition and release year as strings).
   Verify support against Microsoft at selection time. Keep existing engines and versions on adoption or upgrade.
   Pin `kavoshStart` to the latest KavoshStart release tag (`gh release view -R bagdeli/KavoshStart --json tagName`). Never copy the illustrative `vX.Y.Z` from the example and never use the reserved `self` value in a consumer project.
   The example's relative `$schema` resolves inside intake. In a consumer, omit this optional editor hint or use
   `https://raw.githubusercontent.com/bagdeli/KavoshStart/<exact-tag>/intake/kavosh.project.schema.json`
   with the same published tag as `kavoshStart`. Refresh it with that pin.
   For a UI project, pin a selected package and version under `ui.designSystem`. If the owner selects custom UI without a package, record scope, ownership and actual RTL/accessibility/licensing responsibilities in the existing project decision. UI-1 permits owner-operated custom UI without an extra ADR (with a warning); only a selected formal team process requires an approved scoped `ui.exceptionADR`. Never invent a package pin.
   Never publish consumer-private package names, URLs or evidence in public KavoshStart.
2. For a project of **any tier**, default to `acceptance.mode: none` and omit `review.teamProcess` (or set it `false`). Use the existing request and real checks. Reuse explicitly selected scope tracking. Never infer it from size, team conventions or sensitivity.
3. Write `PROJECT.md` from `templates/common/PROJECT.md` — compact, Persian, no live status. Its architecture-decision table records settled G1–G10 choices/source references; detailed rationale and unresolved questions stay in the existing Spec/Issue. Do not add unsupported manifest keys or a parallel decision tracker.
4. Show both to the owner. Continue only after confirmation.

### Step 4 — Repository and scaffold
1. If the repository does not exist, **ask** the owner before creating it (`gh repo create bagdeli/<repo> --private`).
2. Clone it, put `kavosh.project.json` at the root, then run:
   ```bash
   python3 <KavoshStart>/scripts/scaffold.py <path-to-repo>
   ```
   The script copies `templates/common` + `templates/tier/<Tier>` + `templates/runtime/<Runtime>` (if present),
   fills placeholders from the manifest and refuses to overwrite existing files.
3. Replace every remaining `TODO(kavosh)` marker. Create the project code skeleton for the chosen stack and make
   the **command contract** work (`make setup | lint | test | build | check`, rule `CI-8`).
4. If `ui.kind` is not `none`: follow [`standard/10-design-systems.md`](standard/10-design-systems.md).
   If a package was chosen, use its pinned version in the **consumer repository** and comply with its licence/consumer contract.
   For approved custom UI, follow the recorded scope and UI-1 responsibilities from Step 3. Do not copy components without authority.
5. `make check` must pass locally.
6. First commit directly on `main` is allowed **only** for this initial scaffold of an empty repository:
   `chore: scaffold from KavoshStart <version>` with the agent `Co-Authored-By` trailer. Everything after it goes through PRs.
7. Run `bash <KavoshStart>/scripts/bootstrap-repo.sh bagdeli/<repo>` (dry-run), show the output, and run it
   with `--apply` only after the owner agrees. G10 explicitly asks whether GitHub-native protection for `main` is selected. Only G10=YES, actual feature eligibility and the owner’s authorization for the exact settings mutation allow `--main-ruleset --apply`. Legacy `--rulesets` also changes tag rules and needs separately scoped approval; G10=NO or unresolved never creates/changes rulesets; an existing protection is never removed automatically. Read back effective enforcement: a dry-run, requested flag, local guard or HTTP 403 is not a server-side protection receipt. BR-6/BR-7/PR-7 and real CI/release gates apply either way. Then `bash scripts/install-agent-guards.sh` inside the repo.
8. **Runner (CI-1/2):** a private repository may select an available
   **self-hosted runner on an existing approved host** with non-root account/file/socket/credential containment; a second server/VM or separate ADR is not a default requirement.
   Reject untrusted fork/PR code and contain runner secrets and credentials.
   For private GitHub-hosted usage, **explicit authorization** must first be
   requested and received from the designated human billing owner for this exact run. Only after
   approval, manually dispatch 'ci' and 'kavosh' for the current PR/head SHA;
   stale heads fail closed. A budget field or generic permission to work is
   not a one-run spending approval. Public standard GitHub-hosted is free for
   Actions minutes; public self-hosted also requires CI-2 isolation review.
   Hosted does not imply private Test/Production access. T1/static 'none'
   creates no workflows: require real local 'make check' evidence, never
   bypass an existing failed required check.
9. **Only selected persistent Test/Production environments (DEP-7/8):** green CI is not an installed product release. With the default Kavosh pull deployer, use its existing project-scoped units and real `--verify-environment` identity/health check. For an owner-approved native/custom adapter, use its **actual equivalent** source/version/health and recovery checks; do not install Kavosh systemd units, a separate Test server or an extra VM just to do an ordinary upstream maintenance update. Temporary previews cannot impersonate a canonical environment.

### Step 5 — Backlog
1. For a sizeable team **if useful**, create a release milestone; a sole owner may deliver the first usable version with the existing Issue/PR/Release and no additional milestone.
2. Create issues for genuine independently trackable work, especially when a team needs coordination; a single owner does not need a new Issue, Epic or Spec per small change. Human Issues use exactly one `type:*` label only with `review.teamProcess=true` (`WK-1`); owner-operated work uses its real scope and existing record without artificial labels. Do not inflate a template into a prerequisite for implementing the first small product slice.
3. Only for `acceptance.mode=continuous`, populate `acceptance/scope.json` with AC IDs, owner, issue, risk and evidence. Use `repository::required` for CI and `step::` followed by the exact test step name for applicable Actions checks. Follow [ACC-3](standard/11-continuous-acceptance.md). Keep live status in GitHub.
4. Use coherent, independently reviewable capability deliveries (`WK-6`, `PR-3`), not one PR per source requirement or intake answer. Plan criteria, assertions and risk-sized evidence with the implementation; reconcile them at capability closure. Shared evidence may cover multiple criteria only with actual traceability. Explicit not-needed decisions create no feature/test/receipt work.
5. Post the backlog summary to the owner (issue links only; do not write live backlog/status into a file — `SRC-1`).

### Step 6 — Hand over
Report: repository URL, tier/runtime/capabilities, budget, the first 3 tasks you recommend, anything the owner must do
manually (e.g. the Actions access setting). Stop.

---

## §2 ADOPT an existing repository
1. Run `bash scripts/audit-repo.sh bagdeli/<repo>` (read-only). Summarise findings against `standard/RULES.md`.
2. Run the intake (§1 steps 1–3) using existing answers and actual project choices; ask only missing or changed decisions. Explicitly recover D3 workload and G9 test scope and G10 YES/NO GitHub main-protection choice before considering any explicitly requested additional infrastructure; default NO for extra team infrastructure only (never infer G10=NO). Do not restart the project or re-approve unchanged choices. Examples from another product do not authorize work on that product.
3. Propose an adoption plan in phases using [`adoption/ADOPTION.md`](adoption/ADOPTION.md). One authorized scope can cover routine phases. Let the agent order them and reuse that decision. Ask only for missing authority or a material scope change.
4. Scaffold with `scaffold.py --adopt`: existing files are never overwritten; the script writes
   `*.kavosh-new` next to them for you to merge in a PR.
5. Governance remains `enforce: true`. If the audit finds legacy failures, fix or document their scope; `enforce: false` is not a green-check shortcut.
6. Destructive steps (deleting branches, closing issues, rewriting docs) only with explicit owner approval, one phase at a time.

## §3 UPGRADE

For an **owner-selected upgrade** from any older stable major, use [the versioned compatibility matrix](docs/migrations/direct-upgrade-compatibility.md). Only an **actually published exact tag** can be adopted. Do not convert every legacy requirement or mature dependency's internal proof into new acceptance rows, new runners or heavy suites. Preserve accepted evidence only where actual source/version/environment coverage remains valid; reconcile obsolete requirements through their own approved scope, without forging PASS.

1. Read the KavoshStart `CHANGELOG.md` between the pinned version and the target and classify every change that affects governance, acceptance, security, release, deploy, CI, agent controls or templates.
2. Use one dedicated PR (usually the Dependabot PR that bumps `bagdeli/KavoshStart/...@vX.Y.Z`): set `kavosh.project.json` → `kavoshStart` to the same exact tag (REL-6), apply template changes listed in the changelog, and update all reusable workflow pins together. Title: `chore(kavosh): upgrade KavoshStart to vX.Y.Z`.
3. Remove legacy `adoptionPhase: true`; it is not a valid long-running operating mode. Governance stays enforcing. If a specific rule cannot yet be met, record a bounded exception with owner, risk, compensating control and review/expiry instead of disabling governance.
4. Apply the [v11 migration](docs/migrations/direct-upgrade-compatibility.md#v11) on upgrade. Preserve current scope and valid technical checks. Use the same owner decision at every size. Resolve missing evidence against the actual test or source. Do not ask for a decision model, change the scope silently, or claim unverified success.
5. Run the repository audit/governance and `make check`; resolve new violations or explicitly disposition genuine external blockers. Do not bundle unrelated product features into the upgrade PR.
6. Design-system package upgrades use a separate PR and exact version. Capture actual rendered/RTL/mobile evidence only for relevant render or interaction changes; do not publish private consumer details in this public standard.

## §4 WORK on an authorized task (every day)

**Bounded delivery is not unstructured development.** Before non-trivial editing, state the accepted outcome,
existing canonical implementation/data owner, affected callers and focused verification in the existing task/PR.
Use a short plan for multi-step work; do not add a parallel service, data writer or fallback without a real decision.
Keep one coherent change, actual regression/negative checks where risk warrants them, and a truthful handoff.
A bare template is not a Ready PR. Missing formal risk fields are advisory for solo work; an explicitly understated
risk for sensitive paths is not. Block the affected uncertain action, not unrelated authorized development.


For a new or changed material test/requirement, state **why it exists**, which released upstream/native contract already covers it, which product integration gap remains and which focused observation detects that gap. Only run expensive/specialist tests at the relevant risk/lifecycle decision. For duplicated/stale criteria, propose a reviewed change to the existing owning Issue/Spec/PR, not a new test package. Do not bypass existing failed mandatory checks. Prefer fast deterministic feedback, dependency-only caching (CI-9), and affected-test selection only when the exact diff and all relevant inputs are understood; unknown impact means full verification. Never reuse a previous PASS as a current execution result. Reuse acceptance evidence only within its existing valid provenance and scope; see [CI guidance](standard/04-ci-runners-minutes.md). Measure an actual bottleneck before adding selection infrastructure; keep a small fast suite simple.

0. Complete the relevant §0 checks first. A newer standards tag alone does **not** route ordinary WORK to UPGRADE. Upgrade is a separate owner-selected action, unless a real applicable incompatibility/security blocker needs a scoped resolution.
1. Read the actual task request and the existing Issue/PR/Spec **if one exists**; use the project's `AGENTS.md` and affected settled architecture decisions. Do not manufacture an Issue, Epic or new decision record to start a bounded fix. Reopen only decisions affected by this scope.
2. Prefer a short-lived branch and PR. Use BR-2 for structured branches with `review.teamProcess=true`. Reuse the owner’s explicit delivery choice within its scope.
3. Prefer a coherent PR. If the owner selects [direct delivery](standard/03-branches-prs-releases.md#delivery), use one linear commit on fresh main ending with `Kavosh-Delivery: direct` from the registered owner account. Respect existing branch settings and open PR checks. In this path keep context and verification in the task or commit, skip PR-only steps and verify main. Never use a failed check as permission to switch paths.
4. Implement one coherent packet; run focused verification plus the project's actual required semantic `check` command. The scaffold uses `make check` by default, but adopted projects may provide a different documented adapter (CI-8). Do not force unrelated heavy suites to run for documentation-only work. Private hosted billing still requires prior owner consent.
5. Summarize the actual change, verification result and relevant outstanding decisions in the existing task, commit or PR. `Risk`, `Capabilities`, Issue mapping and `AI involvement` are required only for the explicitly chosen team process or optional continuous-acceptance protocol, not for owner-operated work. Do not report an unverified outcome as done (FLOW-2).
6. For PRs only, mark ready. Recheck base, mergeability, exact head, required green checks, unresolved review threads and blockers immediately before merge.
   - `low` / `medium`: when all required gates are complete, the agent may perform the ordinary Squash merge on the exact current head without asking the owner to click Merge.
   - `high` / `critical`, control-plane, security/trust-boundary, destructive-data or release-policy change: require an explicit human decision for the current scope first; after that decision the agent may perform the mechanical merge.
   - A generic "continue/proceed" is execution authority only; it is never acceptance, merge, release or waiver authority (FLOW-1).
   - Never use `--admin`, bypass protection, or merge a red/missing check.
7. If the branch is stale or `main` moved materially, refresh/rebase based on conflict and risk rather than a universal age threshold. Branch age remains a health signal, not proof that the change is unsafe (BR-3).

## Scoped hard stops — pause only the dependent unsafe operation
- Creating/deleting repositories, deleting branches or tags, closing issues you did not create.
- Production data changes and credentials require direct human authorization scoped to the current action/scope; high/critical **merge or release decisions** also require exact-scope human authorization, one authorized owner is sufficient. Ordinary preparation, focused tests and safe edits can continue. SETAD/Moadian/bank credentials, OTP/CAPTCHA and signing keys are never handled by agents.
- A real security, source integrity, release or authorization gate would have to be bypassed to finish the dependent action. Report the exact blocker; **continue unrelated authorized development** without fabricating approval or PASS.
- A CI dispatch would consume shared quota without direct, bounded owner approval.
