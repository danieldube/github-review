# Historical pytest review evaluation

This fixture scores reviews produced by `review-pr` against four human-reviewed changes from `pytest-dev/pytest`. In the same-account cycle, `address-review` handles feedback between reviews. Setup publishes reproductions in `danieldube/pytest-review-evaluation` after checking that the repository is private. All references and evaluation outputs stay in this project. The scripts use Python 3.12+, Git, and an authenticated GitHub CLI.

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

Install the Air CLI and the `review-pr` and `address-review` skills for the underlying agent. Use an authenticated GitHub account that authored the mapped PR, and give the agent GitHub access under that same account. Run from the evaluation project with a separate target clone.

```sh
python evaluation/pytest/run_cycle.py 5 --checkout /path/to/pytest-review-evaluation
```

The runner starts a fresh interactive session for each round. It runs `review-pr` for the initial review, `address-review` for correction rounds, and `review-pr` again for follow-up reviews. It defaults to `air agents run codex --`. Use `--agent-command` to select another interactive launcher that accepts a prompt as its final argument. Confirm each publication plan in the agent session and exit the session when the skill finishes. The runner reads GitHub before deciding whether to start the next session. It pauses when a round has no verified progress, requires human action, or reaches the session limit. Rerun the same command to continue from GitHub.

The runner uses GitHub's review threads to decide whether to start a correction round. Same-account completion requires a submitted review comment from the PR author on the current head and zero open review threads, including outdated ones. A fresh PR without a review remains pending. Thread closure measures the end of the feedback cycle. Required checks and any remaining blockers still belong in the review summary. Use `--judge-command` with the runner to refresh the report after it stops, or evaluate separately.

## Repeat the evaluation with a different skill revision

Keep the four cases and the evaluator revision fixed for a comparison. Record the evaluator commit, the commits or tree hashes for `review-pr` and `address-review`, the reviewer and judge models and settings, the CLI versions, the GitHub account and approval procedure, and the test environment. If the experiment changes only `review-pr`, keep `address-review` at the previous revision. Copy the complete skill directories, including their references, and verify that each fresh session loads the intended copies. The version in `SKILL.md` can stay the same across commits.

### Create a clean run

Create new PRs from the same pinned base and head commits. Each old PR retains its history and remains available as evidence. `setup.py` normally reuses a saved PR mapping. To get fresh PRs, give setup a run-specific mapping with new head branch names and no `target_pr` entries. The base branches can be reused because setup verifies their pinned commits.

Run the following from the evaluation checkout after activating its Python environment. Choose a new `run_id` made of letters, digits and hyphens. `guest_root` is a sibling directory for reviewer checkouts. The directory under `results/runs/` holds the harness and evidence for this run.

```bash
run_id=2027-01-15-review-skill
run_root="$PWD/evaluation/pytest/results/runs/$run_id"
harness="$run_root/harness/evaluation/pytest"
guest_root="$(dirname "$PWD")/pytest-review-$run_id"
mkdir -p -- "${run_root%/*}" &&
mkdir -- "$run_root" &&
mkdir -p -- "$harness/results" "$guest_root" &&
cp evaluation/pytest/*.py evaluation/pytest/cases.json "$harness/" &&
(cd "$harness" && python - "$run_id" <<'PY'
import sys

from common import load_cases, private_target, write_json
from setup import MAPPING, refs

run_id = sys.argv[1]
repository_id = private_target()
write_json(MAPPING, {
    str(case["pr"]): {
        "repository_id": repository_id,
        "status": "planned",
        "head_ref": f"{refs(case)[1]}-{run_id}",
    }
    for case in load_cases()
})
PY
) &&
python "$harness/setup.py"
```

Check that all four mappings are `ready` and correspond to open PRs with the pinned base and head, no review history, and no existing threads or discussion. Use the generated PR numbers throughout the run. If setup is interrupted, keep the same run ID and mapping. Inspect any skipped cases before invoking reviewers. A skipped case can lose its planned `head_ref`; restore that entry with the same run-specific ref before retrying setup. Once reviews begin, use the saved mapping and advance the existing PR branches through the correction rounds.

### Run the isolated sessions

Use a separate target clone per PR so rounds can run independently. Install the selected skills at repository scope in each disposable clone, or copy them and exclude those local files with the clone's `.git/info/exclude`. Keep the harness, earlier run archives, expected findings and judge inputs outside the reviewer checkouts. Give each new session only the target PR and ordinary project context. Keep the GitHub identity consistent and use `COMMENTED` reviews in same-account mode.

With Air, run one instance per target. The runner starts a fresh session per round and decides between `review-pr` and `address-review` using GitHub state.

```bash
pr=REPLACE_WITH_MAPPED_PR_NUMBER
checkout="$guest_root/pr-$pr"
git clone git@github.com:danieldube/pytest-review-evaluation.git "$checkout"
# Install and verify the selected skill copies in this checkout first.
python "$harness/run_cycle.py" "$pr" --checkout "$checkout"
```

For a noninteractive Codex run, launch `codex exec` in the target checkout, use `--json` to record the `thread.started` ID, and use `-o` to save the complete publication preview outside the checkout. Ask the agent to stop at the skill's approval step. Show the preview to the operator and use `codex exec resume SESSION_ID` in the same checkout to pass back the explicit approval. The resumed session rechecks the head, publishes, and verifies the approved actions. Start a fresh session for the next round. The runner's `--agent-command` option can wrap this launcher, and `--max-sessions 1` is useful when the operator handles approval and resume separately. A preview-only turn produces the expected `Paused. No new review or author progress was verified on GitHub.` message.

In same-account mode, distinguish reviewer follow-up replies from author replies by their substance and placement in the review sequence. A reviewer can add a follow-up to an existing thread after submitting a follow-up review on the same head. The runner can interpret that reply as author progress because both use the same login. If it selects the wrong next round, invoke `address-review` in a fresh session with the PR and a link to the outstanding reviewer reply. Resume normal runner operation after the fix and reply are verified.

Confirm each publication plan if the evaluation covers the skills' default workflow. If the operator explicitly authorizes a different approval procedure for the experiment, record its scope with the results. Keep approval handling consistent when comparing runs. Keep testing isolated and verify subprocesses import the source from the reviewed revision. In the recorded run, a disposable Git archive in Bubblewrap, a read-only virtualenv with its editable source path mapped to the archive, and version metadata generated for that revision gave a reliable `python -m pytest` run. Record failures or unavailable gates in the review even when the feedback cycle can finish.

### Score and archive

When all four cases meet the same-account completion rule, run the evaluator from the copied harness. Set `JUDGE_MODEL` to the model you selected for this comparison and use the same configuration for each run.

```bash
reviewer=$(gh api user --jq .login)
python "$harness/evaluate.py" --reviewer "$reviewer" --same-account \
  --judge-command "codex exec --model $JUDGE_MODEL --ephemeral --ignore-user-config --no-read-memories --no-subagents --sandbox read-only --skip-git-repo-check -"
```

Keep the mapping, per-PR archives, judge inputs and responses, scores, report and run configuration with the run ID. Verify that the report scored four cases. For an incremental refresh, reuse a prior judge response only if the judge configuration and the entire input are identical. Compare detection, valid additional findings, false positives and uncertain findings case by case. Record any differences in the cases, agent configuration or approval procedure that limit the comparison.

### Recorded run

On 2026-12-29, target PRs #2 and #3 already had review history, so they were recreated as #6 and #7. The untouched #4 and #5 completed the four-case mapping. `review-pr` and `address-review` came from commit `f5967ed29eaae7ff5b09b5546721fd035cd33565`. The run used Codex CLI 0.180.0, `danieldube` in both roles, isolated target checkouts, and a fresh noninteractive session per round. Publication approvals were relayed through the IDE and sent back to the session before publishing. The Codex CLI default judge model was used, without an explicit model pin.

The final report is at `results/runs/2026-12-29/fresh/report.md` in the original evaluation checkout. The four initial reviews detected 2 of 13 reference findings and produced 16 additional valid findings, zero judged false positives and two uncertain findings. The earlier baseline report under the same run ID covers only the two previously completed cases. Compare those two cases directly when using that baseline.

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
