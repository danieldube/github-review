# Changelog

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
