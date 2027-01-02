# Changelog

## Unreleased

- Check independent caller guarantees before publishing an initial PR review, with guidance for CLI failures, deprecations and data transformations.

## 0.4.1

- Use GitHub line ranges for inline review findings that need multiple contiguous lines, and verify both endpoints after publication.

## 0.4.0

- Rename the project to GitHub Workflow Skills, the Python distribution and installer command to `github-workflow-skills`, and the Python package to `github_workflow_skills`.
- Uninstall `professional-pr-review` with pip, install the new distribution, and run `github-workflow-skills install` in the same scope to update your managed installation. Skill IDs and deployment recovery remain compatible. See the [upgrade instructions](README.md#upgrade-from-professional-github-pr-review).

## 0.3.0

- Add `implement-increment` to evaluate GitHub issues or written proposals and deliver verified increments through pull requests.
- Install and update all three skills together through `pr-review`. Re-run install after upgrading the CLI to add the new skill to an existing managed installation.

## 0.2.4

- Use the developer's existing working tree for verified PR checkouts by default in both skills. Reuse local build state, guard against overwriting local files and require user authorization for a separate checkout.
- Safely update initialized submodules whose recorded commits change during PR checkout or refresh.
- Ask before running checkout hooks in the main repository or submodules during a PR checkout or refresh.

## 0.2.3

- Fetch and verify the current PR head in an isolated local checkout in both skills. Preserve existing work and retain unpublished fixes for recovery.

## 0.2.2

- Require one manual approval of the planned GitHub writes in both skills before publication.

## 0.2.1

- Require `address-review` to publish validated fixes and verify the PR head and replies before reporting readiness for another review round.

## 0.2.0

- Add the `address-review` Agent Skill for evaluating review feedback, fixing justified findings and replying on GitHub.
- Manage both skills together through `pr-review`. Running `pr-review install` again updates an existing managed installation, including reviewer-only installations.

## 0.1.0

- Add the portable `review-pr` Agent Skill for independently reviewing GitHub pull requests.
- Add a Python CLI for validating and managing personal and repository-scope deployments.
- Add deployment tests, behavioral scenarios, pre-commit hooks and GitHub Actions validation.
