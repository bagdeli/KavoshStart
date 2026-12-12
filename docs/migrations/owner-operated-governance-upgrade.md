# Owner-operated governance — v8.0.0 and later exact-version migration

KavoshStart **v8.0.0 was officially published** with the owner-operated default. Consumers remain on their existing exact pins until their owner chooses a scoped upgrade; newer follow-up fixes also require a published tag and a project-owned upgrade PR. Do not turn freshness advisories into mandatory work interruptions.

## One existing owner decision (no new questionnaire)
Reuse D3/G9. In v10 one agent can handle routine decisions at any size. Ask only about genuine unresolved requirements.

For a solo project, each answer defaults to **no/not selected**, not a hidden blocker or deferred YES. Use real source CI, risk-sized tests and one genuine owner decision. For a team with an accepted reason, opt into each requested service explicitly and review its cost.

## Proposed manifest examples
Owner-operated T2:
```json
{"acceptance":{"mode":"none"},"review":{"teamProcess":false}}
```
The new PR-process relaxation takes effect only when the consumer **explicitly pins a published major that contains it**. Earlier pinned versions retain their former enforcement. An existing private TEST runner may keep its three built-in labels; no automatic runner re-registration or other consumer mutation occurs.
Optional scope tracking when already needed
```json
{"acceptance":{"mode":"continuous"}}
```

Use the [v11 migration](direct-upgrade-compatibility.md#v11) for current delivery and evidence.

## Release and safety boundaries
- Only an **actually published exact major** can be adopted. Update manifest and all version-pinned callers atomically in a project-owned PR.
- Preserve actual prior outcomes. Change scope only on an explicit owner decision. Never mark missing evidence as accepted.
- No source CI PASS without a successful exact-source run; no Test environment health claim without actual identity/health checks. Prevent untrusted runner code from reading production secrets.
- For third-party use, satisfy actual License/NOTICE/Corresponding Source obligations; the optional external lawyer is not a substitute for compliance.
- Keep scoped tests and reuse the owner decision. Limit infrastructure to actual needs.

## Out of scope
No consumer repository changes, no retroactive migration, no built-in App service, no forced QA suite or new entitlement/legal subsystem. Historical standard decisions remain preserved by version.

## Balanced owner-operated process (published in v9.0.0)

The published v9.0.0 process keeps one scoped outcome, existing architecture/data owners, a short plan when needed,
real focused tests and current-source required checks. It does not authorize unplanned development. Ready human PRs
need actual context; false low-risk claims on sensitive paths fail. Formal team metadata, doc-size caps and Issue/Spec
scaffolding become optional/advisory. Generated custom adapters do not acquire Compose/systemd implicitly.

Review existing templates and adapter choices together. Do not delete a real suite or silently set a previously
selected team/continuous contract to false. Core checks always execute; full conformance remains for changed technical
boundaries, main integration and release verification. An omitted full suite is reported NOT_RUN, not PASS.
