# GitHub context, publication and replies

## Identify the work

Resolve a PR URL or number, review URL or ID, or comment permalink to one repository and PR. Prefer an explicit review or comment selection. A PR-only request covers outstanding review feedback on that PR. Confirm material ambiguity before editing or replying. Verify the authenticated identity, the base and head revisions, and the actual head repository and ref, including fork PRs.

Using an existing authorized integration, retrieve the PR description and diff, commit history, submitted reviews with their bodies, and inline threads with replies, including outdated and resolved threads for context. Read relevant timeline comments and follow pagination at every level. For a selected review, collect its inline comments and actionable summary findings, with surrounding discussion for context. For a PR-only request, use the history to identify outstanding findings and existing verified dispositions. Account for each selected review comment that calls for a response, including questions and follow-ups. Acknowledge purely informational comments when the user asks for an answer to every comment.

## Check out the current PR

Use fresh PR metadata and fetch the actual head ref from the verified head repository, or fetch the base repository's GitHub PR head ref (`refs/pull/<number>/head`). Verify that the fetched commit matches the recorded head SHA before switching to it. Verify the resulting checkout before evaluating or editing code. Fetch the recorded base and prior revisions as needed for comparisons. A cached branch or synthetic merge ref does not establish the PR head. Keep the verified head repository and branch as the publication target regardless of the ref used for fetching.

Use the developer's existing working tree for the PR repository by default so its build environment remains available. Use a matching working tree explicitly selected by the user or the matching current working tree. Confirm the path if the intended working tree is unclear. Use a separate worktree or clone only at the user's request or with their approval.

Before switching or refreshing, record the path and starting branch or detached SHA. Check for staged, unstaged and untracked changes and dirty submodules with `git status --porcelain --untracked-files=all --ignore-submodules=none` or an equivalent check. Check separately for in-progress Git operations. If any are present, leave the checkout as found and explain the blocker. Use a checkout operation that refuses to overwrite ignored files and avoids automatic submodule checkout, such as `git checkout --detach --no-overwrite-ignore --no-recurse-submodules <verified-head-sha>`. Treat a refusal as a blocker. Do not automatically stash, clean, force a switch, reset a branch or move an existing branch ref. Verify HEAD after switching. Complete the submodule checks below before using the checkout.

For both the initial switch and every refresh:

1. Before switching, compare the recorded submodule commits in the current and target revisions. Plan updates only for initialized submodules whose recorded commit changes, including initialized nested submodules. Verify that each is at the commit recorded by its current parent, with no staged, unstaged or untracked changes and no Git operation in progress. Treat a pre-existing mismatch as local work. Leave uninitialized submodules untouched during the switch.
2. Before changing either checkout, make sure each target commit is available in its submodule repository. If necessary, fetch from a verified remote using the existing authorization. Verify the source separately if the PR changes the submodule URL. Do not automatically rewrite local submodule configuration. Compare ignored paths with paths the target would write, including file and directory collisions. If a target is unavailable, an initialized submodule would be removed or replaced, or an update would overwrite an ignored file, stop and report the path and reason.
3. Switch the main repository without recursion, then switch the planned submodules parent-first to their exact target commits with a detached, non-forced checkout that refuses to overwrite ignored files and disables recursion. For example, use `git -C "<submodule-path>" checkout --detach --no-overwrite-ignore --no-recurse-submodules <target-submodule-sha>`. Recheck each submodule's starting commit and local state before moving it. Verify the main HEAD, the updated submodule commits and the resulting clean status. Verify any other submodules needed for validation before using them.

If the switch stops partway through, report the actual main HEAD and which submodule paths did not reach their target commits. Treat the checkout as incomplete and withhold validation that depends on it. Do not force updates or automatically roll back over local work.

If checkout is blocked or cannot be verified, offer a separate checkout where feasible and wait for approval before using it. Continue independent read-only assessment where possible, disclose the limitation and withhold fixes and replies that require local verification.

If GitHub's head advances, preserve the round's fixes, fetch and verify the new head, and repeat the checkout safeguards before switching. Reassess findings, reapply applicable changes and rerun affected checks. Follow the publication rules below when the revision changes after approval.

On every exit, leave the existing working tree at its resulting revision and report its path, starting branch or SHA and final HEAD if it was switched. Do not restore it automatically. Keep unpublished fix commits reachable from a local recovery branch, including when working with a detached HEAD. Keep any working tree containing uncommitted fixes. Remove only temporary checkouts and refs created by this round and only after verifying that unpublished fixes will survive cleanup. Report the recovery branch or retained checkout path and any cleanup failure.

## Manual approval

Refresh the PR head and relevant discussion. Prepare any validated fix commit locally, check publication prerequisites including submodule availability, and reconcile the drafted replies against GitHub. If no writes remain, skip approval and verify the existing state.

Show one concise preview with the PR link and current head. For a proposed push, show the destination repository and branch, fix commit and SHA, what changed, and validation results. Make the diff available for inspection. List the planned replies with their destinations and draft text. If publication is already blocked or the user requests no push, include only permitted replies and describe the actual state in their drafts.

Ask the user to approve the whole plan once and wait for an explicit affirmative response before any GitHub write. Invocation, silence and tool permission do not count as approval. A decline, requested change to the plan or unavailable approval ends publication for this run with no writes. Preserve local work.

Recheck the head, relevant discussion and publication prerequisites after approval. If the plan or its supporting evidence materially changes, stop writes that are no longer covered and report the actual state. A revised plan requires a new invocation. An unchanged approved reply may still be posted if its supporting evidence remains valid. Retry an unchanged approved action only after readback proves it missing.

## Publish fixes

Refresh the PR metadata before publishing. If the head repository, branch or revision changed, preserve your work and reassess affected findings against the current head. Reapply relevant changes and rerun affected checks as needed. A different push requires a new invocation and approval. Commit only the validated changes for this round. Publish only a fast-forward from the exact head SHA used for validation. Require the branch update itself to reject a different current SHA, even if the candidate would still be a fast-forward after a rewind. Target the verified PR head repository and full branch ref, including for fork PRs, and respect repository protections.

Before any branch update, inspect the commits being published for added or changed submodule gitlinks or URLs. Verify that every newly referenced submodule commit is fetchable by SHA from the URL a fresh reviewer checkout would use, including when a URL change redirects an unchanged gitlink. Resolve relative URLs against the repository URL used for that checkout. Use a fresh clone or an empty temporary repository fetching from the verified URL, so locally cached objects cannot satisfy the check. Apply the same check to dependencies needed for a recursive checkout. If a dependency is unavailable or you cannot verify it, preserve the fix locally and report the submodule path, commit SHA and reason as a publication blocker.

Once submodule availability is verified or the fix introduces no submodule dependencies, proceed with the approved branch update. With Git, set `expected` to the validated head SHA, `candidate` to the validated fix commit SHA, `remote` to the verified destination, and `ref` to the single destination `refs/heads/...` ref. Run the ancestry check before using an explicit lease:

```sh
git merge-base --is-ancestor "$expected" "$candidate" &&
  git push --recurse-submodules=no --no-follow-tags --force-with-lease="$ref:$expected" "$remote" "$candidate:$ref"
```

The ancestry check enforces the fast-forward and the lease guards the expected head at push time. The `--no-follow-tags` flag prevents Git from publishing reachable annotated tags when `push.followTags` is enabled. The `--recurse-submodules=no` flag prevents Git from publishing to submodule repositories when `push.recurseSubmodules` enables recursive pushes. After the same submodule checks, an integration may use an equivalent conditional update that enforces the fast-forward and expected head and updates only the PR branch. If the available tools cannot guarantee those conditions, preserve the fix locally and report the publication blocker.

Read the PR head back from GitHub and confirm the intended fixes are present on the current revision. On a timeout or ambiguous result, check the remote state before retrying. On a concurrent update or rejected push, diagnose the cause and retry only when a safe, authorized recovery is available. If publication remains blocked, preserve the work and record the reason. When all dispositions can be verified on the existing PR head, proceed without creating a commit.

## Publish replies

Use the original inline thread for inline feedback. Address relevant follow-ups by quoting a short phrase or identifying the author if the API can only reply to the thread root. An authorized host integration can reply directly, or an authenticated GitHub CLI can use the [review comment replies endpoint](https://docs.github.com/en/rest/pulls/comments#create-a-reply-for-a-review-comment) with the top-level review comment ID. For findings in the review body, use a timeline response linking to the review and identify the covered items. Use a direct reply where supported.

When the verified PR contains the proposed fix, a literal 👍 comment is enough. An emoji reaction alone leaves no reply. For an alternative fix, name the change and why it addresses the concern. For an existing fix or a declined finding, cite evidence. For an open question or blocker, explain what remains. If the fix is verified only locally, say so in the reply and mention any relevant validation limitation. Use concise, respectful wording.

Before posting, refresh the head and the relevant discussion for concurrent changes. If either changed materially, reassess affected findings. Reuse an existing reply only when its identity, content and supporting evidence still match the disposition. If a push fails after approval, withhold any reply whose approved text depends on the push succeeding. Report the blocker to the user. Post only approved replies that still accurately describe the verified state. If reply access is unavailable, complete safe local work and report which replies remain pending.

After a write, use a fresh GitHub read to confirm the reply's body, identity and placement. If a write times out, reconcile using fresh reads before retrying. Retry only when absence is established and the write remains safe. When the result is uncertain, report it as unverified. After verifying the replies, refresh the PR head and relevant discussion before reporting completion. If anything changed materially, reassess affected dispositions, verify the current state and correct stale replies only within the approved plan.
