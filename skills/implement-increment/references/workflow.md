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

Refresh the target branch and record the exact base commit used to assess the diff and verify the increment. Check for conflicting upstream changes. Integrate relevant updates without overwriting existing work and reverify affected behavior. Check for an existing PR for this branch before creating one.

Before the first GitHub write, present a publication preview with the target repository, base ref and exact base commit SHA, head repository and branch, exact head commit SHA, and proposed push. Identify the existing PR by URL or preview its creation, and include the PR title and description and any planned draft or ready transition. If promotion is needed to run required checks, preview a conditional return to draft if those checks remain failed or unverified. Make the diff available and obtain explicit approval of the plan. Recheck relevant revisions and evidence before publication. If the plan changes materially, obtain approval for the revised plan. If approval or access is unavailable, preserve the local branch and report the blocker.

Push the verified branch and create or update a focused PR. Prefer draft during verification. Explain the issue or written proposal, user value, scope, behavior, rationale, decisions and trade-offs, acceptance evidence, compatibility, risks, review focus, and deferred work where applicable. Use a closing reference only for a linked issue fully resolved by the increment.

If you created a PR, read it back and confirm that its base repository, ref, and commit SHA and its head repository, branch, and commit SHA match the approved plan. Record its URL for subsequent checks.

Monitor CI for the locally verified, approved head commit on the approved PR and base. For checks that test the merge result, verify from run metadata or the tested merge commit that they cover the recorded base and head commits. If the tested revisions cannot be established, treat those checks as unverified. Diagnose and resolve actionable failures caused by the increment and stop on persistent or external blockers. If a repair produces a new commit SHA, reverify it locally, update the preview, and obtain fresh explicit approval before pushing it.

Immediately before marking the PR ready, verify the PR identity, base repository, base ref, and current base commit against the approved plan. Confirm that its current head matches the locally verified, approved SHA and that applicable pre-review gates passed for those revisions and that target. If required checks only run after promotion, monitor them for the same target and revisions. Before returning the PR to draft, recheck the same identity and base and head revisions. Return it to draft for failed or unverified required checks only when the approved plan covers the transition or the user explicitly approves it before the write.

Before reporting readiness, independently read back the PR identity, base repository, base ref, current base commit, current head commit, required check results, and draft status. Readiness requires the approved PR and base ref and commit, the locally verified and approved head SHA, passing required checks for that target and those revisions, and a PR out of draft.

If the PR identity, base ref or commit, or head differs from the approved plan at any point, stop readiness actions. Reassess the diff and applicable checks for the current target and revisions, repeat affected verification, and obtain fresh approval for the revised plan before further delivery writes. If verification remains incomplete, withhold the readiness claim and report the actual PR target, base and head commits, and draft status.
