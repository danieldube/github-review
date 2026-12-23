# Evaluate, implement and validate review fixes

## Establish each disposition

Read the PR purpose, applicable repository and directory instructions, acceptance criteria, relevant code and tests, and the discussion around each finding. Compare the reviewed revision with the current head so you can verify prior fixes or superseded assumptions. Track the comment link, underlying concern, evidence, disposition and planned response. Group duplicate defects for implementation while retaining a response for each comment that requires one.

- **Justified.** Identify the expected and actual behavior and the consequence. For testable defects, add or correct a regression test first and run it against the pre-fix behavior. Confirm that it fails for the reason the reviewer identified. Apply the smallest maintainable fix that covers affected paths, rerun the test to confirm it passes, and check nearby behavior and compatibility.
- **Alternative fix.** Evaluate the suggestion in context. If another implementation better satisfies the contract, use it and verify the underlying concern with the same rigor. Keep the scope tied to the finding.
- **Already addressed.** Locate the relevant change or existing guarantee and verify it on the current head. Check the original concern even when GitHub marks the anchor outdated or the thread resolved.
- **Unjustified or optional.** Cite the requirement, caller invariant, test or tradeoff supporting the decision. For optional feedback, assess its concrete benefit and fit with PR scope before adopting or declining it.
- **Needs information or blocked.** Investigate with available evidence first. Ask a focused question or explain the missing dependency or validation. Continue with unrelated findings when possible.

For gaps in test coverage, add a meaningful test and verify it exercises the reported behavior. For documentation-only, mechanical or otherwise non-testable corrections, use the relevant direct check and explain the evidence. When pre-fix execution is unavailable, state what prevented it and record whatever verification is possible. Keep existing test assertions and quality gates intact unless changing them is itself justified by the finding and project requirements.

When a reviewer misunderstands the code, check what a future reader could infer from the same code and docs. If a scoped change would make the intent or invariant easier to discover, make it and explain it in the reply. Ask a focused question if the feedback remains unclear.

## Validate the combined changes

Run the focused checks for each fix, then the applicable test suite, hooks and required checks proportionate to the impact and project rules. Record the commands, results, verified revision or local diff, and any failures or unverified checks. Compare with the baseline when necessary to substantiate a pre-existing failure. Inspect the final diff for unrelated edits and interactions between fixes. Preserve user changes and hand off the validated diff and dispositions to [GitHub publication](github-operations.md#publish-fixes).
