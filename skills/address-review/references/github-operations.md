# GitHub context, publication and replies

## Identify the work

Resolve a PR URL or number, review URL or ID, or comment permalink to one repository and PR. Prefer an explicit review or comment selection. A PR-only request covers outstanding review feedback on that PR. Confirm material ambiguity before editing or replying. Verify the authenticated identity, the base and head revisions, and the actual head repository and ref, including fork PRs. If the current checkout holds unrelated work, use an isolated checkout when available. Preserve existing edits and avoid destructive branch operations.

Using an existing authorized integration, retrieve the PR description and diff, commit history, submitted reviews with their bodies, and inline threads with replies, including outdated and resolved threads for context. Read relevant timeline comments and follow pagination at every level. For a selected review, collect its inline comments and actionable summary findings, with surrounding discussion for context. For a PR-only request, use the history to identify outstanding findings and existing verified dispositions. Account for each selected review comment that calls for a response, including questions and follow-ups. Acknowledge purely informational comments when the user asks for an answer to every comment.

## Publish fixes

Refresh the PR metadata before publishing. If the head repository, branch or revision changed, preserve your work and reassess affected findings against the current head. Reapply relevant changes and rerun affected checks before publishing. Commit only the validated changes for this round. Publish only a fast-forward from the exact head SHA used for validation. Require the branch update itself to reject a different current SHA, even if the candidate would still be a fast-forward after a rewind. Target the verified PR head repository and full branch ref, including for fork PRs, and respect repository protections.

Before any branch update, inspect the commits being published for added or changed submodule gitlinks or URLs. Verify that every newly referenced submodule commit is fetchable by SHA from the URL a fresh reviewer checkout would use, including when a URL change redirects an unchanged gitlink. Resolve relative URLs against the repository URL used for that checkout. Use a fresh clone or an empty temporary repository fetching from the verified URL, so locally cached objects cannot satisfy the check. Apply the same check to dependencies needed for a recursive checkout. If a dependency is unavailable or you cannot verify it, preserve the fix locally and report the submodule path, commit SHA and reason as a publication blocker.

Once submodule availability is verified or the fix introduces no submodule dependencies, proceed with the branch update. With Git, set `expected` to the validated head SHA, `candidate` to the validated fix commit SHA, `remote` to the verified destination, and `ref` to the single destination `refs/heads/...` ref. Run the ancestry check before using an explicit lease:

```sh
git merge-base --is-ancestor "$expected" "$candidate" &&
  git push --recurse-submodules=no --no-follow-tags --force-with-lease="$ref:$expected" "$remote" "$candidate:$ref"
```

The ancestry check enforces the fast-forward and the lease guards the expected head at push time. The `--no-follow-tags` flag prevents Git from publishing reachable annotated tags when `push.followTags` is enabled. The `--recurse-submodules=no` flag prevents Git from publishing to submodule repositories when `push.recurseSubmodules` enables recursive pushes. After the same submodule checks, an integration may use an equivalent conditional update that enforces the fast-forward and expected head and updates only the PR branch. If the available tools cannot guarantee those conditions, preserve the fix locally and report the publication blocker.

Read the PR head back from GitHub and confirm the intended fixes are present on the current revision. On a timeout or ambiguous result, check the remote state before retrying. On a concurrent update or rejected push, diagnose the cause and retry only when a safe, authorized recovery is available. If publication remains blocked, preserve the work and record the reason. When all dispositions can be verified on the existing PR head, proceed without creating a commit.

## Publish replies

Use the original inline thread for inline feedback. Address relevant follow-ups by quoting a short phrase or identifying the author if the API can only reply to the thread root. An authorized host integration can reply directly, or an authenticated GitHub CLI can use the [review comment replies endpoint](https://docs.github.com/en/rest/pulls/comments#create-a-reply-for-a-review-comment) with the top-level review comment ID. For findings in the review body, use a timeline response linking to the review and identify the covered items. Use a direct reply where supported.

When the verified PR contains the proposed fix, a literal 👍 comment is enough. An emoji reaction alone leaves no reply. For an alternative fix, name the change and why it addresses the concern. For an existing fix or a declined finding, cite evidence. For an open question or blocker, explain what remains. If the fix is verified only locally, say so in the reply and mention any relevant validation limitation. Use concise, respectful wording.

Before posting, refresh the head and the relevant discussion for concurrent changes. If either changed materially, reassess affected findings. Reuse an existing reply only when its identity, content and supporting evidence still match the disposition. If authorized replies are possible while a fix is blocked, reply honestly about the blocker. If reply access is unavailable, complete safe local work and report which replies remain pending.

After a write, use a fresh GitHub read to confirm the reply's body, identity and placement. If a write times out, reconcile using fresh reads before retrying. Retry only when absence is established and the write remains safe. When the result is uncertain, report it as unverified. After verifying the replies, refresh the PR head and relevant discussion before reporting completion. If anything changed materially, reassess affected dispositions, verify the current state and update stale replies where authorized.
