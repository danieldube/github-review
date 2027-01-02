# Initial architecture

The MVP accepts one explicit issue, then coordinates the three existing skills in the operator's local environment. Each role starts in a separate context. GitHub policy independently determines who can publish a formal approval and who can merge. Keep orchestration separate from the existing package and skill installation path. The current package and CLI remain the entry points for standalone skills.

| Responsibility | Input and observable result |
| --- | --- |
| Local workflow control | Issue URL, operator mandate, configured workspace; next stage or a structured terminal/waiting outcome |
| Environment validation | Canonical repository and target, checkout revision, IDE project, required MCP capabilities, hooks and tests; revision-bound preflight evidence |
| Role invocation | An explicit skill, scoped authority and immutable context; validated result, evidence pointers, or a specific blocker |
| GitHub verification | Actual issue, PR, review and check records; compare current revision and policies to the configured gates |
| Recovery | Local run intent and remote observations; reconcile ambiguous effects before any retry and preserve unpublished work |
| Reporting | State, consumed or unknown budget, checked revisions and evidence links, and the next safe action |

Implement → verify PR → review → correct → re-review. Check the current head and base, configured local and CI checks, actionable findings, formal review eligibility, and delegated authority before merge. Bind reviewed head to the merge operation where supported. Reconcile integration and issue closure separately, including squash or rebase evidence. If effects are ambiguous, suspend related writes. A successful role result is evidence to inspect.

Keep waits, limits, and transitions deterministic. Refuse ambiguous projects or concurrent workspace changes. A workspace lock coordinates factory processes; Git status, revision and IDE identity must also be rechecked because operator activity can occur outside that lock. Record intent before effects and use fresh Git/GitHub reads during recovery. Redact diagnostics and scope authority at the execution boundary, including IDE tool calls.

## Decision records

[ADR 001](adr/001-local-control-and-recovery.md) covers workflow and recovery. [ADR 002](adr/002-execution-authority.md) covers environment and write boundaries. Both are proposed pending experiments. The [research catalog](../research/references.md) records comparative evidence.

For a material decision, record status, affected requirements, problem, constraints, reference revisions and evidence, candidate approaches and a small in-house option. Compare functional fit, architectural and implementation complexity, maintenance, testability, operation, reliability, recovery, security, cost, compatibility and dependencies. Include consequences, limitations, verification and reconsideration triggers. Use a proposed record for decisions contingent on experiments; preserve prior records through supersession.
