# ADR 0022 — Owner-operated standards by default

The v8.0.0 tag preserves the original decision. See [ADR 0024](0024-owner-delivery.md) for the current model.

Project size determines test coverage and risk. The owner selects the outcome and authorizes sensitive actions. The agent plans and verifies routine work within scope. Use the existing request and real CI. The default `acceptance.mode=none` is valid for every tier.

- **Licences:** actual copyright, notice, source, network and contractual duties are not optional. The owner may elect counsel for unresolved material ambiguity but the public standard does not assume an outside lawyer or demand signatures per package. If duties remain genuinely incompatible, stop **that affected use/distribution** until resolved.
- **Test/CI:** an available restricted non-root self-hosted account on an owner-approved existing host can suffice. A separate physical server, VM, dedicated new Runner or ADR document is optional; never expose production credentials/root-equivalent capabilities to untrusted PR code.
- **Delivery efficiency:** no new global workflow, rule engine, second evidence ledger, review form, arbitrary per-PR heavy test or repeated upstream suite. Existing focused validators protect actual trust boundaries. Optional unused templates are not installed automatically.
