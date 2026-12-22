# Professional GitHub PR Review

`review-pr` is an instruction-only [Agent Skill](https://agentskills.io/specification) that conducts one independent GitHub review round per invocation. It assesses production readiness, publishes its decision and verifies the result in GitHub. On a subsequent invocation it reconstructs the history from GitHub and verifies corrections. Codex and Copilot use the same [skill directory](skills/review-pr/). Python is needed only for the optional deployment CLI.

## Install

Use Python 3.12 or newer for the CLI and Git for repository scope. From a checked-out release, create and activate a dedicated virtual environment. This keeps the `pr-review` command and Python packages isolated from your system and other projects.

On macOS or Linux, run:

```sh
python3 -m venv .venv
. .venv/bin/activate
```

In Windows PowerShell, run:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install from the checkout with `python -m pip install .`, or install a wheel built from the release with `python -m pip install path/to/wheel.whl`. Both commands select a local package directly.

```sh
python -m pip install .
pr-review validate
pr-review install
pr-review status
```

Personal scope deploys to `~/.agents/skills/review-pr/`. For a project-only installation, run the following from the target Git working tree. Add `--repo /path/to/checkout` to select a different working tree.

```sh
pr-review install --scope repo
pr-review status --scope repo
```

Choose one scope for a given project to keep a single discoverable copy. `status` reports the scoped path and installed and available version. The CLI guards the selected destination and preserves installations in other locations.

### Update or remove

Install the intended CLI release first, then run `pr-review update` to apply its bundled skill. The command can also restore an older version when run with that release's CLI. `pr-review uninstall` removes the intact managed deployment. Use `--scope repo` for either command if you installed at repository scope.

The installer compares tracked file contents before adding, replacing or removing a skill. It refuses to modify a destination it cannot verify, including native installs and packages with local edits. Keep a copy of local changes and manage the conflicting installation using its original method. Successful uninstall retains parent directories and a small deployment lock in `.agents/`. If an update process is interrupted between renames, the next modifying command checks and recovers the previous complete directory. An abrupt process exit can leave a hidden staging or cleanup directory under `.agents/`. These directories are outside skill discovery.

### Use GitHub CLI instead

With a GitHub CLI release that includes `gh skill`, install once at the shared project scope. Replace `OWNER/REPO` with the published skill repository when available. Run from the target project.

```sh
gh skill install OWNER/REPO review-pr --agent codex --scope project
gh skill update review-pr --dry-run
gh skill update review-pr
```

Use `review-pr@v0.1.0` on install to select that exact tag. From a different project, a local checkout is also installable with `gh skill install /path/to/checkout review-pr --from-local --agent codex --scope project`. Local installation was verified with GitHub CLI 2.108.0. That version skipped updates for this local-source copy. Use the remote repository form for native update tracking. Native updates from a published repository remain unverified here. For personal placement, GitHub CLI accepts `--dir "$HOME/.agents/skills"`, and the same option can direct its update scan there. [GitHub CLI install manual](https://cli.github.com/manual/gh_skill_install) · [GitHub CLI update manual](https://cli.github.com/manual/gh_skill_update)

## Invoke a review

| Host | Example and discovery |
| --- | --- |
| Codex CLI and compatible Codex IDE clients | Use `$review-pr 42` in the repository or provide a PR URL. Use the skill picker if available. Restart the session if it misses a change. [Codex skill documentation](https://developers.openai.com/codex/skills) |
| GitHub Copilot CLI | Use `/review-pr 42` or name the skill in the prompt. Run `/skills reload` and `/skills get review-pr` to check discovery. [Copilot CLI skill documentation](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills) |
| Compatible Copilot IDE agents | Use a prompt such as “Use the review-pr skill to review https://github.com/OWNER/REPO/pull/42.” Check the client's configured skill roots and invocation UI. [VS Code Agent Skills reference](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) |

The same invocation works for initial and later reviews. It accepts PR and review URLs or identifiers with enough repository context. For reused or ambiguous IDs, supply the URL. Invoke it again once corrections are ready.

The host needs an existing GitHub identity and authorized tools for complete PR history, code and check results, formal reviews, inline comments and suggestions, reactions, replies, and thread state changes. GitHub eligibility, branch protection and the host's approval prompts apply. Connector capabilities differ. When required operations are unavailable, the skill asks for guidance. GitHub's built-in Copilot Code Review service does not provide the agent execution interface described here. The skill's decisions depend on the host's evidence and judgment.

## Develop and validate

Create and activate a dedicated virtual environment using the [setup above](#install). Use pip 25.1 or newer in that environment, then install the project and pinned development tools. Install the Git hook once in a development checkout.

```sh
python -m pip install -e . --group dev
pre-commit install
pre-commit run --all-files
python -m pytest --cov=professional_pr_review --cov-report=term-missing
pr-review validate
python -m build
python -m twine check --strict dist/*
python tests/integration/smoke_distribution.py dist/*.whl
```

GitHub Actions runs the checks and distribution build on Linux, and the pytest matrix covers Linux, macOS and Windows. The automated tests exercise deployment in isolated directories. The wheel smoke test checks that packaged files match the canonical tree and uses a fresh virtual environment outside the checkout.

Use the [behavioral acceptance scenarios](tests/scenarios/README.md) to evaluate the same observable results in both hosts. Skill discovery was verified at both scopes with Codex CLI 0.179.0 and GitHub Copilot CLI 1.0.129. The re-review revision-change case received an independent tabletop assessment. Live invocation, GitHub review publication and IDE discovery remain unverified.

## Maintain and release

Update the [functional specification](specification/requirements.md), the canonical skill and the applicable acceptance scenarios together. Update the version in `pyproject.toml` and `skills/review-pr/SKILL.md`, record changes in [CHANGELOG.md](CHANGELOG.md), and run the complete validation suite from a clean checkout. Build the source distribution and wheel and verify the wheel from the source distribution. Once authorized to publish, tag the exact validated revision as `vX.Y.Z` and use its artifacts for the release. The repository's canonical `skills/review-pr` directory is directly discoverable by compatible native installers.
