# ADR 002 · Role isolation and write authority

**Status** Proposed. Host launch, billing and GitHub identities are experiment gates.

**Context** V01–V02, E05, L03–L06, R06 and R08. See [authority and workspace research](../../research/references.md#authority-and-workspace). Preserve standalone publication approval and independently enforce the operator mandate.

| Option | Fit and trade-offs |
| --- | --- |
| Autonomous sessions with unrestricted existing credentials | Fast to prototype. Tool permissions, identity and side effects cannot reliably be enforced across channels. |
| Hosted workflow with constrained write jobs | Clear credential boundaries and reusable GitHub gates, but moves execution away from the verified local IDE environment. |
| Local isolated role sessions and constrained writes | Preserves current tooling if the experiment succeeds. A write boundary adds a contract to verify, supports least privilege and makes retry decisions observable. |

**Proposal** Prefer a local role invocation with write actions constrained by trusted configuration and independently checked against the mandate. Determine whether existing tools can enforce those constraints or a narrowly scoped write interface is needed. A prompt or session boundary is insufficient as a permission control. Keep merge credentials and privileges outside implementation and review contexts. Stop if formal approval cannot be obtained under actual policy.

**Verification and limits** Run the same discovery, target selection, failing test and hook fixture in Air IDE and each supported non-interactive candidate. Record active auth/billing class with no secrets and whether sessions appear in Air. Verify denials across CLI, IDE/MCP and GitHub, independently test eligible approval and stale evidence, and resolve configured risk and budget semantics. Reconsider launch and write boundaries if targets, permissions or observability cannot be established. For self-development, pin the stable runner and skills outside the candidate checkout and require independent comparison and authorized promotion.
