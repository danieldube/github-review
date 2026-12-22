# Engineering assessment

Apply the following where relevant to the increment and its production environment.

| Dimension | Evidence to inspect |
| --- | --- |
| Correctness | Requirements, acceptance criteria, algorithms, contracts, input and output, boundaries, exceptions, invariants, transitions, failure paths, regressions and backward compatibility. |
| Architecture | Boundaries, ownership, cohesion, coupling, dependencies, encapsulation, abstractions, simplicity, justified extensibility and long-term maintenance cost. Identify concrete consequences of design choices. |
| Implementation | Language and compiler constraints, lifecycle and resource ownership, data integrity, concurrency, error handling and recovery, duplication, dead code, names and conventions. |
| Production behavior | Invalid and hostile inputs, trust boundaries, dependency and supply-chain policy, resource exhaustion, propagation and recovery, performance, supported platforms, runtimes, config, migration, reproducible builds, observability and operational readiness. Review security defensively. |
| Verification | How acceptance, unit, integration, boundary, failure and regression tests detect incorrect behavior. Examine assertions, determinism, independence and maintainability. Verify that modified criteria, tests, CI and hooks retain necessary guarantees. Green results and high coverage alone are insufficient. |
| Documentation | Affected specs, ADRs, APIs, configuration, build, test, user, deployment, migration and operations guidance. Check stale statements and missing guidance. Require documentation where it provides information readers need. |

Follow each suspected defect through the relevant code and execution conditions. Check whether surrounding guarantees, intentional behavior or established decisions disprove it. Verify consequences through safe tests or other direct evidence where feasible. Independently establish whether author explanations, other reviewers' conclusions and automation claims hold. Evaluate changes against project-specific requirements and cite the applicable rule when reporting a violation.

Publish issues with a concrete consequence and achievable resolution. Group symptoms by underlying cause. Discard disproved concerns and subjective preferences. Avoid speculative abstractions. Investigate before asking the author. When evidence cannot settle a relevant point, ask a focused question describing the uncertainty, assess the answer independently and withhold approval only when the uncertainty materially prevents assessment. State material assumptions and limits without treating them as facts.
