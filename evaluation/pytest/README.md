# Historical pytest review evaluation

This fixture evaluates the installed `review-pr` skill against four human-reviewed changes from `pytest-dev/pytest`. Setup publishes reproductions in `danieldube/pytest-review-evaluation` after checking that the repository is private. All references and evaluation outputs stay in this project. The scripts use Python 3.12+, Git, and an authenticated GitHub CLI.

## Set up the reproductions

```sh
python evaluation/pytest/setup.py
```

The account running setup needs target push and PR creation permissions. Git uses the protocol configured in `gh`. SSH requires an existing trusted GitHub host key and working SSH credentials. HTTPS credentials need permission to push the historical `.github/workflows/` files.

Setup reads the specified upstream PR and review, checks each reference comment against the review and pinned original commit, and fetches exact objects into a temporary bare Git repository. It uses a historical base candidate from the upstream integration branch at the review time. It checks the resulting merge base against the pinned merge base and GitHub's comparison. The script compares both diffs and checks the published GitHub diff. Diff verification normalizes blob abbreviation lengths and hunk labels. A revision with unavailable objects or inconsistent historical evidence is reported as skipped. Publication failures are reported separately. Reruns reuse the original PR and leave later review corrections in place. Setup uses disposable branches in the private target and prints its PR numbers. If the repository is recreated under the same name, setup rebuilds the mapping using the new GitHub repository ID.

GitHub's review record pins the head but does not archive the base branch tip or PR description for that review. The base candidates in `cases.json` come from querying commits reachable from the first parent of each upstream integration commit with the review submission time as the cutoff. Comparing each reviewed head with both the time-cutoff candidate and that integration parent produced the same merge base. Setup recovers reviewed titles from the upstream rename timeline. The pinned descriptions come from the original PR text and available edit history, with upstream issue references and templates removed.

## Run the review rounds

Open a separate clone of the private pytest repository in a fresh session with the skill installed. Start the session there so its workspace does not contain this evaluation, its expected findings, or its results. Give the reviewer only the target PR number and ordinary project context. Use the same eligible reviewer account for each round. GitHub does not allow the PR author to approve their own PR, so use a separate account with access to the private repository if setup ran under your usual account.

Invoke `$review-pr #PR_NUMBER` for each printed target number. Follow the skill's publication approval step. Apply any corrections to the target PR's existing head branch and use further review rounds until the reviewer approves the current head. Keep the initial review and its comments on GitHub, including resolved threads.

## Run a same-account cycle with Air

Install the Air CLI and both skills for the underlying agent. Use an authenticated GitHub account that authored the mapped PR, and give the agent GitHub access under that same account. Run from the evaluation project with a separate target clone.

```sh
python evaluation/pytest/run_cycle.py 5 --checkout /path/to/pytest-review-evaluation
```

The runner starts a fresh interactive session for each review or correction round. It defaults to `air agents run codex --`. Use `--agent-command` to select another interactive launcher that accepts a prompt as its final argument. Confirm each publication plan in the agent session and exit the session when the skill finishes. The runner reads GitHub before deciding whether to start the next session. It pauses when a round has no verified progress, requires human action, or reaches the session limit. Rerun the same command to continue from GitHub.

The runner uses GitHub's review threads to decide whether to start a correction round. Same-account completion requires a submitted review comment from the PR author on the current head and zero open review threads, including outdated ones. A fresh PR without a review remains pending. Thread closure measures the end of the feedback cycle. Required checks and any remaining blockers still belong in the review summary. Use `--judge-command` with the runner to refresh the report after it stops, or evaluate separately.

## Evaluate

```sh
python evaluation/pytest/evaluate.py --reviewer AGENT_LOGIN
python evaluation/pytest/evaluate.py --reviewer AGENT_LOGIN \
  --judge-command 'codex exec --ephemeral --sandbox read-only --skip-git-repo-check -'
```

Pass `--same-account` to count current-head reviews from PR authors when all threads are resolved. Formal approval remains the completion criterion for other reviewers. The report names the completion outcome for each finished cycle.

Use a separate judge session after review. The judge command is split into arguments and launched in a temporary directory. It receives a complete prompt and JSON evidence on stdin and must return the requested JSON object on stdout. Pin the judge model and configuration when comparing runs. The command above is an example for an independently authenticated Codex CLI. A wrapper for another model can implement the same stdin/stdout contract. Use a judge authorized to receive the private pull request data and reference findings.

The evaluator saves the configured account's review submissions, inline comments and replies, and conversation comments, including inline comments on resolved threads. Approval requires that account's latest active approval or change request to be an approval on the current head. Unapproved cases show as pending and can be listed without a judge. Scoring uses the first submitted review on the pinned initial head, its inline comments, the verified diff, and available pre-submission GitHub checks. Later review rounds and unanchored conversation comments remain available in the archive. GitHub serves current comment bodies, so edits or deletions can affect the evidence. Local gate results are available to the judge when documented in the review. The judge can mark claims or the initial decision uncertain when the evidence is insufficient.

The report gives detection as matched reference findings divided by all reference findings for scored PRs. Precision is matched reference findings plus additional valid findings divided by determinate findings. The reported false-positive rate is the false-positive fraction of determinate findings. Uncertain findings are counted separately. Findings are deduplicated semantically and categorized as defects, improvements, or style. Grouped reference findings require coverage of their material parts. Treat the results as an estimate for this historical sample.

The Git-ignored `results/` directory holds `mapping.json`, `report.md`, review archives, judge inputs and responses, and validated scores. Keep these files outside the reviewer workspace.

## Add a case or run the tests

Add an object to `cases.json` with the upstream `pr` and `review` IDs, the reviewed `head` and historical `base` SHAs, the verified `merge_base`, a blinded `description`, and the `expected` finding objects. Each finding has a stable `id`, a semantic `text` description, and its GitHub inline `comments` IDs from the specified review. Set the optional `title` if you have historical title evidence that GitHub's rename timeline lacks. Rerun setup to publish the new case.

```sh
python -m pytest evaluation/pytest
python -m ruff check evaluation/pytest
python -m ruff format --check evaluation/pytest
python -m mypy evaluation/pytest
```
