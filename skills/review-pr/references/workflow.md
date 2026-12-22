# Context, review phases and validation

## Reconstruct the context

Read the entire current PR description for purpose, intended behavior, acceptance criteria, scope, exclusions and constraints. Read its commits, reviews, general discussion and every inline thread and reply, including resolved and outdated threads. Retrieve prior explanations, decisions, validation and current CI. Pin the base and head and identify the revision covered by the authenticated reviewer's last applicable submitted review. Treat other reviewers' work as evidence to assess independently. If your identity has no applicable prior review, conduct an initial review. Assess any existing discussions in either phase. Recover material context without relying on chat memory. If history or the prior revision cannot be recovered, report the gap and withhold approval when it prevents a reliable assessment.

Read applicable repository and directory instructions, README and contribution guides, specs, ADRs, coding and testing rules, and quality configurations. Establish their scope and whether provisions are mandatory. Investigate ambiguities and contradictions. Ask when material and unresolved. Independently scrutinize proposed changes to requirements and gates before relying on them.

Compare the description to the actual increment. Trace behavior and reported verification to evidence. Identify missing promises, inaccurate assumptions, undisclosed behavior, unnecessary complexity and scope expansion. Distinguish supporting changes from unrelated work. Established requirements govern. Request clarification or correction for material discrepancies.

## Check out and inspect the current PR

Use the base and head SHAs from fresh PR metadata. Fetch the head from the verified head repository and ref or from the base repository's GitHub PR head ref (`refs/pull/<number>/head`). Verify that the fetched commit matches the recorded head SHA before switching to it. Fetch the recorded base and any prior reviewed revision needed for comparisons. A cached branch or GitHub's synthetic merge ref does not establish the PR head. If the head moves, refresh metadata, repeat the checkout safeguards and reassess affected evidence.

Use the developer's existing working tree for the PR repository by default so its build environment remains available. Use a matching working tree explicitly selected by the user or the matching current working tree. Confirm the path if the intended working tree is unclear. Use a separate worktree or clone only at the user's request or with their approval.

Before switching or refreshing, record the path and starting branch or detached SHA. Check for staged, unstaged and untracked changes and dirty submodules with `git status --porcelain --untracked-files=all --ignore-submodules=none` or an equivalent check. Check separately for in-progress Git operations. If any are present, leave the checkout as found and explain the blocker. Use a checkout operation that refuses to overwrite ignored files and avoids automatic submodule checkout, such as `git checkout --detach --no-overwrite-ignore --no-recurse-submodules <verified-head-sha>`. Treat a refusal as a blocker. Do not automatically stash, clean, force a switch, reset a branch or move an existing branch ref. Verify HEAD after switching. Complete the submodule checks below before using the checkout.

For both the initial switch and every refresh:

1. Before switching, compare the recorded submodule commits in the current and target revisions. Plan updates only for initialized submodules whose recorded commit changes, including initialized nested submodules. Verify that each is at the commit recorded by its current parent, with no staged, unstaged or untracked changes and no Git operation in progress. Treat a pre-existing mismatch as local work. Leave uninitialized submodules untouched during the switch.
2. Before changing either checkout, make sure each target commit is available in its submodule repository. If necessary, fetch from a verified remote using the existing authorization. Verify the source separately if the PR changes the submodule URL. Do not automatically rewrite local submodule configuration. Compare ignored paths with paths the target would write, including file and directory collisions. If a target is unavailable, an initialized submodule would be removed or replaced, or an update would overwrite an ignored file, stop and report the path and reason.
3. Switch the main repository without recursion, then switch the planned submodules parent-first to their exact target commits with a detached, non-forced checkout that refuses to overwrite ignored files and disables recursion. For example, use `git -C "<submodule-path>" checkout --detach --no-overwrite-ignore --no-recurse-submodules <target-submodule-sha>`. Recheck each submodule's starting commit and local state before moving it. Verify the main HEAD, the updated submodule commits and the resulting clean status. Verify any other submodules needed for validation before using them.

If the switch stops partway through, report the actual main HEAD and which submodule paths did not reach their target commits. Treat the checkout as incomplete and withhold validation that depends on it. Do not force updates or automatically roll back over local work.

If checkout is blocked or cannot be verified, offer a separate checkout where feasible and wait for approval before using it. Continue independent read-only assessment where possible, disclose the limitation and withhold approval.

Use the checkout to trace callers and dependencies, check hypotheses and validate concrete suggestions with focused tests or reproductions when feasible. Apply experimental suggestions only in a disposable copy under suitable isolation. Keep the reviewed checkout at the verified head and disclose any suggestion you could not verify. Reuse the existing build environment only when execution satisfies the safety conditions below.

On every exit, leave the existing working tree at its resulting revision and report its path, starting branch or SHA and final HEAD if it was switched. Do not restore it automatically. Remove only temporary checkouts, experiment files and refs created by this round. Report any retained resources or cleanup failure.

## Initial review

Spend the bulk of review effort here. Trace affected code beyond the diff through dependencies, callers, consumers and operational flows. Cover all relevant changed files, requirements, components and engineering dimensions. Before publishing, check for omissions, disprove candidates where possible and consolidate duplicates. Complete relevant analysis before publishing a decision. If coverage is materially incomplete, record the gap and withhold approval.

## Re-review

Compare the current increment and the change since your last reviewed revision, including rewritten history or changed base where relevant. Read each finding's whole conversation before judging it. Verify the underlying concern against current code and its callers. Independently assess explanations, alternative fixes, tests and regressions. A claimed fix or outdated comment alone is insufficient.

Review problems introduced by corrections normally. For previously missed, unrelated issues, consider production impact, correctness, reliability, security, mandatory rules, material maintenance cost and the cost of another round. Report significant defects and genuine blockers. Omit minor unrelated improvements.

## Validate and recheck

Account for all configured pre-commit hooks, the complete project test suite and all applicable mandatory quality gates. Establish each gate's result from CI only when its job, configuration, coverage and revision substantiate the claim. Inspect changes to tests and quality gates for weakening. Run missing validations under suitable isolation for untrusted code, keeping credentials, writable user files and production resources out of reach. If suitable execution is unavailable, report the gate as unverified. Distinguish passed, failed and unverifiable gates. No exceptions for pre-existing failures or green but incomplete CI.

Before publication, refresh base, head and relevant discussion, PR metadata and validation. If anything material changes, re-evaluate affected claims and approval conditions for the current increment. If you cannot complete that review in this round, report the obstacle.

When the target keeps moving before submission and you cannot establish a stable reviewed revision, stop without submitting a review. Use a comment review for incomplete assessment when you can establish its target and revision. If GitHub advances after submission, preserve the submitted review as a record of the inspected revision. Verify its actual state and report that the new revision remains unreviewed. Head movement alone does not call for dismissal or a replacement review.

After publication or reuse, refresh the same material approval evidence even when base and head are unchanged. Compare it with the evidence used for the decision, accounting for the round's own verified writes. If a change invalidates the outcome, or if you cannot obtain the necessary evidence, report the actual submitted decision and why it cannot be confirmed for the current state. Preserve the submitted record unless an authorized, warranted correction can be made and independently verified. Do not claim completion or current approval while the discrepancy remains.
