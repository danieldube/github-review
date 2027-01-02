# Working in this repository

- Read the [mission](MISSION.md), [skill specification](specification/requirements.md), and applicable [factory requirements](specification/software-factory.md). Check the issue, discussion, dependencies, and active PRs before editing.
- Keep the installer and each existing skill independently usable. Preserve interactive approval and the operator's configured development environment. Consult the [architecture and ADR process](docs/architecture/README.md) before material design changes.
- Use one bounded GitHub issue and reviewable PR per increment. Follow [readiness and completion criteria](docs/development.md). Clarify material objective changes before implementation. Preserve unrelated work and verify the exact target and revision.
- Derive checks from acceptance criteria. For changed testable behavior, reproduce the failure, fix it, and verify the regression. Update affected specifications, scenarios, documentation, and ADRs with the change.
- Run `python -m pytest`, `pre-commit run --all-files`, and `github-workflow-skills validate` in the prepared environment. Run `python -m pytest evaluation/pytest` when touching evaluation or shared contracts. For distribution changes, follow the build, metadata and wheel smoke steps in [CI](.github/workflows/ci.yml).
- Research reference implementations for material decisions. Capture reproducible evidence, compare a small in-house alternative, and record unresolved assumptions as experiments.
- Follow the relevant skill workflow for publication and review. Verify remote artifacts, mandatory checks and revision provenance before declaring readiness or completion.
