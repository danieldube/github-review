# Professional GitHub PR Review

Use Codex or GitHub Copilot to review a GitHub pull request or act on feedback on your own PR. Choose the skill that matches your role.

- [`review-pr`](skills/review-pr/) checks the code, test results, and discussion, then prepares a GitHub review. Run it again after the author pushes fixes to verify the changes.
- [`address-review`](skills/address-review/) evaluates feedback on your PR, tests fixes where applicable, and prepares replies to reviewers.

Both skills show you what they plan to publish and wait for your approval before writing to GitHub. After publishing, they verify the result on GitHub.

## Install the skills

Use the `pr-review` installer to manage both skills together, or [copy the skill folders directly](#install-without-python).

### Set up the installer

Install Git and Python 3.12 or newer. Check your Python version with `python3 --version` on macOS or Linux, or `py -3 --version` on Windows.

To use the command, clone this repository and create a virtual environment. Use these commands on macOS or Linux.

```sh
git clone https://github.com/danieldube/github-review.git
cd github-review
python3 -m venv .venv
. .venv/bin/activate
```

Use these commands in Windows PowerShell.

```powershell
git clone https://github.com/danieldube/github-review.git
cd github-review
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Then install the CLI from the checkout.

```sh
python -m pip install .
```

If you already have a release wheel, use `python -m pip install path/to/wheel.whl` in your active environment.

### Use the skills across repositories

A personal installation puts both skills in `~/.agents/skills/`.

```sh
pr-review install
pr-review status
```

### Use the skills in one repository

With the virtual environment still active, change to the repository where you want to use the skills. Replace the example path with the path to your checkout.

```sh
cd "/path/to/your-repo"
pr-review install --scope repo
pr-review status --scope repo
```

You can run these commands from elsewhere by adding `--repo /path/to/checkout`. A repository installation puts the skills in that project's `.agents/skills/`. Choose one installation scope per project to avoid duplicate skill discovery.

### Install without Python

From this repository, copy the complete [`skills/review-pr`](skills/review-pr/) and [`skills/address-review`](skills/address-review/) folders, including their `references/` subfolders, into `~/.agents/skills/` for personal use or `.agents/skills/` at the root of your target repository. Create the destination directory if needed. To update or remove a manually copied skill, manage its folder directly. [Codex skill locations](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) · [Copilot CLI skill locations](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills#adding-a-skill-that-someone-else-has-created)

### Check that your assistant can see the skills

`pr-review status` checks the files installed by the CLI. After either installation method, open your target repository in your assistant and check that both `review-pr` and `address-review` appear.

- In Codex, open `/skills`. Restart the session if the skills are missing. [Codex skill documentation](https://learn.chatgpt.com/docs/build-skills)
- In GitHub Copilot CLI, run `/skills reload` followed by `/skills list`. [Copilot CLI skill commands](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills#skills-commands-in-the-cli)
- In an IDE, check the skill picker and the client's configured skill directories.

## Before your first review

Open the target repository in Codex or GitHub Copilot and make sure your assistant has authenticated GitHub access. Reviewing requires access to the code, discussion, and checks, plus permission to submit reviews. Addressing feedback requires access to the discussion and permission to push fixes to the PR branch and post replies.

Start with a clean Git working tree. Both skills fetch and verify the current PR head, including for fork PRs, and check it out in your existing working tree by default. They use a detached HEAD so they can work at the exact PR commit and reuse your local build setup. If checkout would run an executable hook, the skill asks before proceeding. The skill reports where it leaves the checkout and where to recover any unpublished fixes.

## Review a PR

Enter the command in your assistant. Replace the example URL with your PR URL.

| Assistant | Command or prompt |
| --- | --- |
| Codex | `$review-pr https://github.com/OWNER/REPO/pull/42` |
| GitHub Copilot CLI | `/review-pr https://github.com/OWNER/REPO/pull/42` |
| Compatible IDE agent | `Use the review-pr skill to review https://github.com/OWNER/REPO/pull/42` |

The skill prepares a review that approves the PR, requests changes, or leaves a comment, depending on what it verifies. Check the preview and approve it when you are ready to publish.

The review covers every distinct, actionable finding that meets the round’s reporting threshold and is supported by evidence. Related symptoms appear together, and existing findings stay in their original discussions.

### Review again after fixes

Run the same command with the same PR URL. The skill reads the earlier review and checks whether the new changes address the findings.

## Address feedback on your PR

| Assistant | Command or prompt |
| --- | --- |
| Codex | `$address-review https://github.com/OWNER/REPO/pull/42` |
| GitHub Copilot CLI | `/address-review https://github.com/OWNER/REPO/pull/42` |
| Compatible IDE agent | `Use the address-review skill to address feedback on https://github.com/OWNER/REPO/pull/42` |

Use the PR URL to cover outstanding feedback, or paste a review or comment permalink to focus on that feedback. The skill evaluates each finding, prepares and tests fixes where applicable, and previews any planned push and replies. You can ask for local-only work in your prompt.

## Update or remove the skills

To update, install the newer CLI from its checkout or wheel first. Then run the install command again to refresh both skills.

```sh
pr-review install
```

Run this command to remove both skills.

```sh
pr-review uninstall
```

Add `--scope repo` to either command for a repository installation. The CLI stops if it finds an unmanaged copy or local edits in either skill directory.

## For developers

The canonical skill files are under [`skills/`](skills/), and the deployment CLI lives in [`src/professional_pr_review/`](src/professional_pr_review/). Update the [functional specification](specification/requirements.md) and [behavioral acceptance scenarios](tests/scenarios/README.md) when changing skill behavior.

Activate the virtual environment from the [installation steps](#install-the-skills). With pip 25.1 or newer, install the project and pinned development tools, then run the checks.

```sh
python -m pip install -e . --group dev
pre-commit install
pre-commit run --all-files
python -m pytest --cov=professional_pr_review --cov-report=term-missing
pr-review validate
```

From a clean checkout, build the release artifacts and check the wheel in a fresh virtual environment. These commands use the current version from `pyproject.toml` as an example. Adjust the wheel filename when the version changes.

```sh
python -m build --outdir build/dist
python -m twine check --strict build/dist/*
python tests/integration/smoke_distribution.py build/dist/professional_pr_review-0.2.4-py3-none-any.whl
```

The automated tests cover deployment. The [acceptance scenarios](tests/scenarios/README.md) describe how to evaluate discovery, review behavior, and GitHub publication in both assistants, and record which checks have been performed.

For a release, update the version in `pyproject.toml` and both `SKILL.md` files, record changes in [CHANGELOG.md](CHANGELOG.md), and run the checks above. Tag the validated revision as `vX.Y.Z` and publish its artifacts when authorized.
