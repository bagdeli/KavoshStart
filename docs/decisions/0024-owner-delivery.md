# ADR 0024 — Owner delivery and source-bound checks

## Decision

Use a PR by default. Allow an explicitly selected direct change on a sole-writer main branch. The pre-push hook checks a single linear commit with the delivery marker. The main guard checks the authenticated account against the previous manifest and validates the checked-out source with the existing governance code. Release still requires CI and main guard on the exact candidate. Existing branch protection takes precedence. PR checks and the version PR keep their normal path.

The owner chooses scope and decides release readiness. Ordinary projects use existing checks. In continuous mode, verify the owner’s Issue closure and actual CI job, scoped steps or configured technical results. A successful job alone cannot establish unexecuted tests. A future deferral needs a matching target. Health and Release use one evaluator. Test staging keeps its own prerequisite checks.

## Trade-offs

Direct delivery moves verification to main. A failure can leave main temporarily unready. Prevent history rewrites and fix or revert with a new commit. The actor check cannot identify who controls an account. Repository write access, runner isolation and authenticated credentials remain material. Do not rely on post-push checks to prevent a push.

## Compatibility

This changes BR-6 and ACC-3 in v11. Preserve pinned releases. See the [migration](../migrations/direct-upgrade-compatibility.md#v11) for source, settings and workflow changes.
