# Development workflow

GitHub issues describe increments and their observable acceptance criteria. Use milestones for delivery outcomes, native sub-issues to show scope, and blocking relationships only for mandatory prerequisites. Preferred order and priority belong in milestone guidance. Before creating work, search existing open and closed issues and active PRs. Preserve discussion and use stable references. If native relationships are unavailable, record explicit linked prerequisites and check them against the resulting graph.

## Definition of Ready

An issue has an unambiguous objective and bounded scope, applicable requirement and scenario IDs, verifiable acceptance criteria, and a verification plan. It becomes executable when mandatory prerequisites are proven, relevant decisions are available, material uncertainties are resolved or are the subject of the issue's experiment, the required operations are authorized, and no competing work is active. Check evidence of integration when the prerequisite requires a code change.

## Definition of Done

- Verify applicable requirements and acceptance criteria. Add appropriate automated checks and regressions, and record revision and scope.
- Pass required hooks, the complete required local test suite, and mandatory CI. Establish the revisions each check covers.
- Verify architecture constraints and update affected ADRs, specifications, user and architecture documentation.
- Obtain independent review and verify the disposition of material findings on the current revision.
- Integrate with delegated authority, independently verify integration in the intended branch, and update or close the associated issue as appropriate.

Apply checks and documentation in proportion to the change. Preparation and investigation PRs can be ready for review before the independent review and integration steps.

## Current baseline

The Python package is a dependency-free installer for Codex and GitHub Copilot skill locations. The source distribution and wheel bundle all three skills. See the [installer instructions](../README.md), [behavioral catalog](../tests/scenarios/README.md), [evaluation runner](../evaluation/pytest/README.md), and [CI](../.github/workflows/ci.yml). CI covers Linux and Windows on Python 3.12–3.14 and has a separate distribution and quality job. The evaluation runner exercises review and correction and supplies evidence for real failure modes such as same-login attribution and incomplete checks.

At base `3fc8cee2509b255b35e3d6333749c0d525b1668b`, Linux Python 3.14.4 passed 46 installer tests, 23 evaluation unit tests, bundle validation and configured pre-commit hooks (symlink hook had no applicable files). The scenario catalogs include live and tabletop verification with separate evidence. Local unit tests alone establish neither host behavior nor autonomous delivery.

Existing [#26](https://github.com/danieldube/github-workflow-skills/issues/26) belongs with process evidence. [#18](https://github.com/danieldube/github-workflow-skills/issues/18) and [#25](https://github.com/danieldube/github-workflow-skills/issues/25) improve the current reviewer, and [#28](https://github.com/danieldube/github-workflow-skills/pull/28) already addresses review coverage. Keep these changes independently reviewable; the MVP can work with the current review contract.
