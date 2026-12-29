# Issue to pull request workflow

## 1. Evaluate

Read the proposal and validate the underlying problem against the project's mission, roadmap, architecture, requirements, repository instructions, and implementation. Look for related issues, PRs, earlier decisions, and existing solutions. Assess broadly applicable user value, scope and architectural fit, implementation and operational costs, usability, testability, and long-term maintenance. Check security, privacy, reliability, performance, compatibility, and whether the increment can be delivered and verified independently.

Challenge assumptions and compare existing capabilities, simpler alternatives, and keeping the current behavior. Record ACCEPT, REVISE, REJECT, DEFER, or NEEDS CLARIFICATION with concrete project evidence. Explain the revised scope for REVISE. Stop before implementation for REJECT or DEFER. For NEEDS CLARIFICATION, ask about the missing decision and reevaluate after the reply.

## 2. Specify and design

Define the smallest cohesive increment that delivers meaningful user value. State the problem, objectives, scope, non-goals, functional and non-functional requirements, and observable acceptance criteria. Identify affected components, contracts, dependencies, invariants, boundary conditions, and failure handling. Compare architectural alternatives, trade-offs, and risks. Specify compatibility, migration, and rollback where applicable. Give each acceptance criterion a verification method.

Resolve material inconsistencies before implementation. Obtain approval for fundamental architecture changes, intentional breaking changes, or a change to the project mission. If the proposal exceeds a single increment, choose an independently deliverable subset and record the deferred work.

## 3. Plan

Order small, verifiable steps by dependency across code, tests, requirements, architecture, documentation, and configuration. Derive acceptance tests from the specification independently of the proposed implementation. Check the plan for completeness, feasibility, consistency, and unnecessary complexity. Use established project artifacts and record significant architecture decisions where the project tracks them.

## 4. Implement

Start an isolated branch from the verified current target branch. Check the existing checkout for local changes and in-progress Git operations. Use a separate checkout if needed to preserve local work or unrelated commits. Establish and record the relevant build and test baseline.

Follow repository conventions. Use RED-GREEN-REFACTOR for behavior changes. Define the expected behavior with a test, observe it fail for the expected reason, implement the behavior, observe the test pass, then refactor with verification. Record the reason and alternative evidence for any justified exception.

Deliver all applicable production code, configuration, tests, requirements, architecture records, user and developer documentation, migration guidance, and release notes. Keep the diff focused and commit cohesive changes according to project conventions.

## 5. Verify

Review the complete branch diff against the target. Assess specification compliance and engineering quality independently. Verify each acceptance criterion with evidence, including that tests detect incorrect behavior, requirements and documentation agree with the code, existing contracts hold as specified, and relevant edge cases, failure modes, and risks are covered. Check that each change serves the increment.

Run all applicable builds, tests, static analysis, linters, and pre-commit checks against the final revision. Inspect actual results, fix relevant findings, and repeat affected verification. Compare failures with the baseline, report unrelated pre-existing failures, and preserve the original requirements and quality gates.

## 6. Deliver

Refresh the target branch and check for conflicting upstream changes. Integrate relevant updates without overwriting existing work and reverify affected behavior. Check for an existing PR for this branch before creating one.

Before the first GitHub write, show the target repository and base, branch and exact commit SHA, proposed push, PR title and description, and any planned draft or ready transition. If promotion is needed to run required checks, preview a conditional return to draft if those checks remain failed or unverified. Make the diff available and obtain explicit approval of the plan. Recheck relevant revisions and evidence before publication. If the plan changes materially, obtain approval for the revised plan. If approval or access is unavailable, preserve the local branch and report the blocker.

Push the verified branch and create or update a focused PR. Prefer draft during verification. Explain the issue or written proposal, user value, scope, behavior, rationale, decisions and trade-offs, acceptance evidence, compatibility, risks, review focus, and deferred work where applicable. Use a closing reference only for a linked issue fully resolved by the increment.

Monitor CI for the locally verified, approved commit SHA and confirm that it is still the PR head. Diagnose and resolve actionable failures caused by the increment and stop on persistent or external blockers. If a repair produces a new commit SHA, reverify it locally, update the preview, and obtain fresh explicit approval before pushing it.

Immediately before marking the PR ready, confirm that its current head matches the locally verified, approved SHA and that applicable pre-review gates passed for that SHA. If required checks only run after promotion, monitor them on the same SHA. If they remain failed or unverified, return the PR to draft only when the approved plan covers that transition or the user explicitly approves it before the write.

Before reporting readiness, independently read back the current PR head, required check results for that SHA, and draft status. Readiness requires the head to match the locally verified, approved SHA, all required checks to pass on it, and the PR to be out of draft. If the head changes at any point, stop readiness actions and reassess the new revision. Repeat affected verification and obtain approval for any revised publication plan. If verification remains incomplete, withhold the readiness claim and report the actual head and draft status.
