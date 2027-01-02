# ADR 001 · Local control and recovery

**Status** Proposed.

**Context** V01–V04, E01–E04, L01–L06 and R01–R05 require recovery across local workspace state and remote effects. See [runtime research](../../research/references.md#workflow-and-recovery).

| Option | Fit and trade-offs |
| --- | --- |
| Orchestration as another skill | Fits an interactive session, but guards and process lifetimes are difficult to make repeatable. Adds a fourth MVP skill. |
| Persistent framework or server | Provides scheduling and durable state, with greater infrastructure, security, resource and deployment costs for one local run. |
| Local deterministic controller | Easy to test with scripted observations and interrupted writes. Reuses the existing Python toolchain and environment. Requires careful local persistence and reconciliation. |

**Proposal** Use a single local process, with Python as the initial implementation candidate, sequential per repository. Use GitHub for issue, PR, reviews and CI truth and Git for local/integrated revision truth. Persist only the local run intent, role/configuration versions, limits and evidence needed to recover an in-flight action. A GitHub-only design loses unpublished state and pre-write intent. Use the existing configured checkout if the environment experiment proves isolation, otherwise assess an explicitly configured worktree using that toolchain.

**Verification and limits** Exercise restart before and after each write, lost response, divergent head/base, takeover, and cancellation. An unknown remote effect is a blocker. Revisit persistence if local storage cannot support safe recovery, if a different host needs to resume in-flight work, or if concurrent scheduling becomes necessary. Revisit Python if the approved host integration requires a materially simpler supported interface.
