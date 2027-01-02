# GitHub Workflow Skills

GitHub Workflow Skills helps you implement an increment, review a pull request, and address review feedback in Codex or GitHub Copilot.

| Skill | When to use it | What it delivers |
| --- | --- | --- |
| [`implement-increment`](skills/implement-increment/) | You have a GitHub issue or written proposal | A decision on the proposal and, for accepted work, a verified increment delivered through a pull request |
| [`review-pr`](skills/review-pr/) | You want an initial or follow-up review of a pull request | A review decision and any findings, verified on GitHub |
| [`address-review`](skills/address-review/) | Your pull request has review feedback | Verified fixes and replies, plus a review request when a follow-up review is due |

The [project mission](MISSION.md) includes a planned autonomous workflow for delivering verified GitHub issues in the operator's local environment. The current release provides three standalone, interactive skills and their installer. Development plans and requirements are in the [factory specification](specification/software-factory.md) and [delivery and coverage overview](docs/roadmap.md).

## Install the skills

Use the `github-workflow-skills` installer to manage all bundled skills together, or [copy the skill folders directly](#install-without-python).

### Set up the installer

Install Git and Python 3.12 or newer. Check your Python version with `python3 --version` on macOS or Linux, or `py -3 --version` on Windows.

To use the command, clone this repository and create a virtual environment. Use these commands on macOS or Linux.

```sh
git clone https://github.com/danieldube/github-workflow-skills.git
cd github-workflow-skills
python3 -m venv .venv
. .venv/bin/activate
```

Use these commands in Windows PowerShell.

```powershell
git clone https://github.com/danieldube/github-workflow-skills.git
cd github-workflow-skills
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Then install the CLI from the checkout.

```sh
python -m pip install .
```

If you already have a release wheel, use `python -m pip install path/to/wheel.whl` in your active environment.

### Use the skills across repositories

A personal installation puts all bundled skills in `~/.agents/skills/`.

```sh
github-workflow-skills install
github-workflow-skills status
```

### Use the skills in one repository

With the virtual environment still active, change to the repository where you want to use the skills. Replace the example path with the path to your checkout.

```sh
cd "/path/to/your-repo"
github-workflow-skills install --scope repo
github-workflow-skills status --scope repo
```

You can run these commands from elsewhere by adding `--repo /path/to/checkout`. A repository installation puts the skills in that project's `.agents/skills/`. Choose one installation scope per project to avoid duplicate skill discovery.

### Install without Python

From this repository, copy the complete [`skills/implement-increment`](skills/implement-increment/), [`skills/review-pr`](skills/review-pr/), and [`skills/address-review`](skills/address-review/) folders, including their `references/` subfolders, into `~/.agents/skills/` for personal use or `.agents/skills/` at the root of your target repository. Create the destination directory if needed. To update or remove a manually copied skill, manage its folder directly. [Codex skill locations](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) · [Copilot CLI skill locations](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills#adding-a-skill-that-someone-else-has-created)

### Check that your assistant can see the skills

`github-workflow-skills status` checks the files installed by the CLI. After either installation method, open your target repository in your assistant and check that `implement-increment`, `review-pr`, and `address-review` appear.

- In Codex, open `/skills`. Restart the session if the skills are missing. [Codex skill documentation](https://learn.chatgpt.com/docs/build-skills)
- In GitHub Copilot CLI, run `/skills reload` followed by `/skills list`. [Copilot CLI skill commands](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills#skills-commands-in-the-cli)
- In an IDE, check the skill picker and the client's configured skill directories.

## Before running a skill

Open the target repository in your assistant and make sure it has authenticated GitHub access for the workflow. Each skill presents a publication preview and requires your explicit approval before writing to GitHub. After publication it verifies the result.

For `review-pr` and `address-review`, start with a clean working tree. These skills fetch and verify the current PR head, including for fork PRs, and use a detached checkout in the existing working tree by default so they can reuse your local build setup. If checkout would run an executable hook, the skill asks before proceeding. The skill reports the final checkout and where to recover any unpublished fixes.

## Implement an increment

Open the target repository in your assistant and supply a GitHub issue URL or a written issue description. A written description can include the problem, expected behavior, and relevant constraints.

| Assistant | Command or prompt |
| --- | --- |
| Codex | `$implement-increment https://github.com/OWNER/REPO/issues/42` |
| GitHub Copilot CLI | `/implement-increment https://github.com/OWNER/REPO/issues/42` |
| Compatible IDE agent | `Use the implement-increment skill to evaluate and deliver this proposal: …` |

The skill evaluates the proposal against project evidence and implements accepted or revised scope on an isolated branch. It verifies required checks on the approved revision before reporting the PR ready for review.

## Review a PR

Enter the command in your assistant. Replace the example URL with your PR URL.

| Assistant | Command or prompt |
| --- | --- |
| Codex | `$review-pr https://github.com/OWNER/REPO/pull/42` |
| GitHub Copilot CLI | `/review-pr https://github.com/OWNER/REPO/pull/42` |
| Compatible IDE agent | `Use the review-pr skill to review https://github.com/OWNER/REPO/pull/42` |

The skill prepares a review that approves the PR, requests changes, or leaves a comment, depending on what it verifies. Check the preview and approve it when you are ready to publish.

The review covers every distinct, actionable finding that meets the round’s reporting threshold and is supported by evidence. Related symptoms appear together, and existing findings stay in their original discussions.

### Follow-up review after fixes

Run the same command with the same PR URL. The skill reads the earlier review and checks whether the new changes address the findings.

## Address feedback on your PR

| Assistant | Command or prompt |
| --- | --- |
| Codex | `$address-review https://github.com/OWNER/REPO/pull/42` |
| GitHub Copilot CLI | `/address-review https://github.com/OWNER/REPO/pull/42` |
| Compatible IDE agent | `Use the address-review skill to address feedback on https://github.com/OWNER/REPO/pull/42` |

Use the PR URL to cover outstanding feedback, or paste a review or comment permalink to focus on that feedback. The skill evaluates each finding, prepares and tests fixes where applicable, and previews any planned push and replies. You can ask for local-only work in your prompt.

## Upgrade from Professional GitHub PR Review

In the environment where you installed the old installer, uninstall its Python distribution and install the new one from the release wheel or updated checkout. From the updated checkout, run:

```sh
python -m pip uninstall professional-pr-review
python -m pip install .
```

If you are using a release wheel, use its path in place of `.`. Then run `github-workflow-skills install` for a personal installation, or `github-workflow-skills install --scope repo` in each repository where you installed the skills. Reuse the same scope so the installer can update the managed skill directories in place and recover any interrupted deployment.

## Update or remove the skills

To update, install the newer CLI from its checkout or wheel first. Then run the install command again to refresh the managed skills, including adding any newly bundled skills.

```sh
github-workflow-skills install
```

Run this command to remove the managed skills.

```sh
github-workflow-skills uninstall
```

Add `--scope repo` to either command for a repository installation. The CLI stops if it finds an unmanaged copy or local edits in any bundled skill directory.

## For developers

The canonical skill files are under [`skills/`](skills/), and the deployment CLI lives in [`src/github_workflow_skills/`](src/github_workflow_skills/). Update the [functional specification](specification/requirements.md) and [behavioral acceptance scenarios](tests/scenarios/README.md) when changing skill behavior.

Activate the virtual environment from the [installation steps](#install-the-skills). With pip 25.1 or newer, install the project and pinned development tools, then run the checks.

```sh
python -m pip install -e . --group dev
pre-commit install
pre-commit run --all-files
python -m pytest --cov=github_workflow_skills --cov-report=term-missing
github-workflow-skills validate
```

From a clean checkout, build the release artifacts and check the wheel in a fresh virtual environment. These commands use the current version from `pyproject.toml` as an example. Adjust the wheel filename when the version changes.

```sh
python -m build --outdir build/dist
python -m twine check --strict build/dist/*
python tests/integration/smoke_distribution.py build/dist/github_workflow_skills-0.4.1-py3-none-any.whl
```

The automated tests cover deployment. The [acceptance scenarios](tests/scenarios/README.md) describe how to evaluate discovery, workflow behavior, and GitHub publication for all three skills in both assistants, and record which checks have been performed.

For a release, update the version in `pyproject.toml` and all bundled `SKILL.md` files, record changes in [CHANGELOG.md](CHANGELOG.md), and run the checks above. Tag the validated revision as `vX.Y.Z` and publish its artifacts when authorized.
