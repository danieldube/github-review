# Professional GitHub PR Review

This project provides two instruction-only [Agent Skills](https://agentskills.io/specification) for Codex and GitHub Copilot.

- [`review-pr`](skills/review-pr/) conducts one independent review round, publishes and verifies its decision on GitHub, and verifies corrections when invoked again.
- [`address-review`](skills/address-review/) evaluates existing feedback from the author's side, fixes justified findings with regression tests where applicable, and replies to reviewers on GitHub.

Python is needed only for the optional deployment CLI.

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

The CLI installs, validates, updates and removes both skills together. Personal scope deploys them under `~/.agents/skills/`. For a project-only installation, run the following from the target Git working tree. Add `--repo /path/to/checkout` to select a different working tree.

```sh
pr-review install --scope repo
pr-review status --scope repo
```

Choose one scope for a given project to keep a single discoverable copy of each skill. `status` reports both skills at that scope.

### Update or remove

Install the intended CLI release first, then run `pr-review install` again to apply its bundled versions. This also adds `address-review` to an intact, managed `review-pr` installation from an earlier release. `pr-review uninstall` removes the managed deployment. Use `--scope repo` for either command if you installed at repository scope.

The installer verifies both destinations before making changes and stops if either contains an unmanaged installation or local edits. It rolls back a failed deployment. After an interruption, the next modifying command recovers the prior deployment before proceeding. The two skills keep separate discovery paths, so a host scanning during a deployment can briefly observe an incomplete set. Successful uninstall retains parent directories and a deployment lock in `.agents/`. An abrupt exit can also leave a hidden staging or cleanup directory under `.agents/` outside skill discovery.

## Invoke a review

| Host | Example and discovery |
| --- | --- |
| Codex CLI and compatible Codex IDE clients | Use `$review-pr 42` in the repository or provide a PR URL. Use the skill picker if available. Restart the session if it misses a change. [Codex skill documentation](https://developers.openai.com/codex/skills) |
| GitHub Copilot CLI | Use `/review-pr 42` or name the skill in the prompt. Run `/skills reload` and `/skills get review-pr` to check discovery. [Copilot CLI skill documentation](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills) |
| Compatible Copilot IDE agents | Use a prompt such as “Use the review-pr skill to review https://github.com/OWNER/REPO/pull/42.” Check the client's configured skill roots and invocation UI. [VS Code Agent Skills reference](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) |

The same invocation works for initial and later reviews. It accepts PR and review URLs or identifiers with enough repository context. For reused or ambiguous IDs, supply the URL. Invoke it again once corrections are ready.

The host needs an existing GitHub identity and authorized tools for complete PR history, code and check results, formal reviews, inline comments and suggestions, reactions, replies, and thread state changes. Before publishing, the skill shows one preview of the review and any other planned GitHub writes, then waits for your approval. GitHub eligibility, branch protection and the host's approval prompts also apply. Connector capabilities differ. When required operations are unavailable, the skill asks for guidance. GitHub's built-in Copilot Code Review service does not provide the agent execution interface described here. The skill's decisions depend on the host's evidence and judgment.

## Address a review

In Codex, invoke `$address-review https://github.com/OWNER/REPO/pull/42`. In Copilot CLI, use `/address-review` with the same URL. In a compatible IDE, choose the skill or name it in your prompt. A review or comment permalink narrows the scope. A PR URL covers outstanding review feedback.

The host needs access to the PR discussion, a checkout for implementing and testing corrections, and permission to push to the PR head and post replies. The skill evaluates each finding and prepares validated fixes locally. It shows one preview of the planned push and replies, including runs with replies only, and waits for your approval. It then verifies the PR head and replies. Runs with no GitHub writes skip the approval prompt. It can reply with 👍 when the PR contains the verified proposed fix. If publication is blocked or you request local-only work, the skill reports what remains before the PR is ready for another review round.

## Local PR checkouts

Both skills fetch and verify the current PR head, including for fork PRs, and check it out in your existing working tree by default so they can reuse your build setup. They use a detached HEAD and report the starting branch or commit and where they left the checkout. The checkout requires a clean working tree and refuses to overwrite ignored files. If an executable checkout hook would run in the main repository or a submodule being switched, the skills warn about possible changes to local files and ask once before proceeding. If switching is blocked, you can resolve the blocker or authorize a separate checkout. The skills report where to recover unpublished fixes.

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

Update the [functional specification](specification/requirements.md), the canonical skills and the applicable acceptance scenarios together. Update the version in `pyproject.toml` and both `SKILL.md` files, record changes in [CHANGELOG.md](CHANGELOG.md), and run the complete validation suite from a clean checkout. Build the source distribution and wheel and verify the wheel from the source distribution. Once authorized to publish, tag the exact validated revision as `vX.Y.Z` and use its artifacts for the release. Both canonical directories under `skills/` are directly discoverable by compatible native installers.
