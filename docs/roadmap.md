# Delivery and coverage

The [system specification](../specification/software-factory.md) defines factory requirements. The [interactive skill specification](../specification/requirements.md) and [existing scenario catalog](../tests/scenarios/README.md) define current behavior. GitHub issues carry increment scope, acceptance and blocking relationships. This overview indexes planned work by stable issue markers. Coverage means that verification is planned.

## Existing evidence

The standalone distribution and interactive skill workflows cover parts of V02, E03–E05, B01 and L01–L05. Keep their D1, P1, C1, V1, I1–I2, R1–R10, F1–F4 and corresponding scenario IDs. They remain subject to their own evidence and live-verification limitations. Reuse review and correction fixtures plus the existing evaluation runner. The autonomous mode, merge integration, unattended Air path and higher-level planning remain future work.

## MVP acceptance

Start from one explicitly supplied issue and the configured local project. Produce one verified PR. Record an independent review finding a genuine defect, a correction with regression coverage, re-review of the current revision, passing required checks, an authorized merge, integration in the intended branch, issue closure and an accurate report. The successful authorized run requires no manual interaction. Exercise missing permissions, unavailable MCP, wrong project, failed checks, non-convergence, interruption, stale approvals, ambiguous effects, workspace conflicts and exhausted limits. See the MVP acceptance increment for observable evidence. The full CSV example in AT05 belongs to continuous specification-driven delivery.

## Open decisions

| Question | Decision gate |
| --- | --- |
| Supported unattended launcher, billing route, session visibility, tests, hooks and project identity | Air experiment. Treat visibility as desirable until the operator decides otherwise. |
| Eligibility, effective GitHub policy and authority across execution channels | GitHub experiment. Start with an already-authorized fixture and record any missing privileges as a blocker. |
| Per-project risk categories, budgets and incomplete usage signals | Operator mandate and role contract. Suspend affected actions when authority or limits cannot be established. |
| Source of truth for stage transitions and recovery under interruption | ADR 001 and recovery evidence. Record unresolved atomicity limitations of remote checks and writes. |
| Integration threshold for planning, triage and architecture/product skills | Derive the smallest viable workflow from actual reference-repository demand and evidence. |

## MVP · Autonomous single-issue delivery

Deliver one supplied issue with the three existing skills. Resolve launch and GitHub identity risks first. The acceptance issue gates release of the MVP.

- `air` · [Verify unattended Codex launch in the configured Air and CLion environment](https://github.com/danieldube/github-workflow-skills/issues?q=is%3Aissue%20%22factory%3Aair%22%20in%3Abody)
- `github` · [Prove GitHub review eligibility and bounded write authority](https://github.com/danieldube/github-workflow-skills/issues?q=is%3Aissue%20%22factory%3Agithub%22%20in%3Abody)
- `preflight` · [Validate one issue against the configured local project](https://github.com/danieldube/github-workflow-skills/issues?q=is%3Aissue%20%22factory%3Apreflight%22%20in%3Abody)
- `contract` · [Define and enforce the three skill handoffs under delegated authority](https://github.com/danieldube/github-workflow-skills/issues?q=is%3Aissue%20%22factory%3Acontract%22%20in%3Abody)
- `implement` · [Turn an explicitly supplied issue into a verified pull request](https://github.com/danieldube/github-workflow-skills/issues?q=is%3Aissue%20%22factory%3Aimplement%22%20in%3Abody)
- `review` · [Verify independent review evidence for the current PR revision](https://github.com/danieldube/github-workflow-skills/issues?q=is%3Aissue%20%22factory%3Areview%22%20in%3Abody)
- `correction` · [Resolve actionable findings and re-review within limits](https://github.com/danieldube/github-workflow-skills/issues?q=is%3Aissue%20%22factory%3Acorrection%22%20in%3Abody)
- `merge` · [Integrate an approved revision and verify issue closure](https://github.com/danieldube/github-workflow-skills/issues?q=is%3Aissue%20%22factory%3Amerge%22%20in%3Abody)
- `recovery` · [Resume and safely cancel interrupted single-issue runs](https://github.com/danieldube/github-workflow-skills/issues?q=is%3Aissue%20%22factory%3Arecovery%22%20in%3Abody)
- `mvp-accept` · [Demonstrate unattended single-issue delivery in a controlled repository](https://github.com/danieldube/github-workflow-skills/issues?q=is%3Aissue%20%22factory%3Amvp-accept%22%20in%3Abody)

## Continuous and specification-driven delivery

Select eligible work deterministically, plan from a specification, then verify the overall integrated outcome.

- `sequence` · [Process eligible GitHub issues sequentially](https://github.com/danieldube/github-workflow-skills/issues?q=is%3Aissue%20%22factory%3Asequence%22%20in%3Abody)
- `plan` · [Plan and maintain specification-linked increments](https://github.com/danieldube/github-workflow-skills/issues?q=is%3Aissue%20%22factory%3Aplan%22%20in%3Abody)
- `overall` · [Verify overall acceptance for integrated specifications](https://github.com/danieldube/github-workflow-skills/issues?q=is%3Aissue%20%22factory%3Aoverall%22%20in%3Abody)

## Backlog, architecture and product evolution

Make triage reusable before adding architecture or product discovery. Independently justified work and an evidenced no-op are both valid.

- `triage` · [Triage and deduplicate existing and incoming issues](https://github.com/danieldube/github-workflow-skills/issues?q=is%3Aissue%20%22factory%3Atriage%22%20in%3Abody)
- `architecture` · [Assess architectural risks and verify proposed safeguards](https://github.com/danieldube/github-workflow-skills/issues?q=is%3Aissue%20%22factory%3Aarchitecture%22%20in%3Abody)
- `product` · [Propose justified improvements from product evidence](https://github.com/danieldube/github-workflow-skills/issues?q=is%3Aissue%20%22factory%3Aproduct%22%20in%3Abody)

## Process improvement and operational maturity

Start evidence analysis when single-issue evidence exists. Pin the executing version for self-development; extend multi-project operation only after sequential recovery is proven.

- `process` · [Diagnose recurring workflow failures using versioned run evidence](https://github.com/danieldube/github-workflow-skills/issues?q=is%3Aissue%20%22factory%3Aprocess%22%20in%3Abody)
- `self` · [Verify and promote candidate workflow versions independently](https://github.com/danieldube/github-workflow-skills/issues?q=is%3Aissue%20%22factory%3Aself%22%20in%3Abody)
- `multi` · [Operate multiple configured projects within independent limits](https://github.com/danieldube/github-workflow-skills/issues?q=is%3Aissue%20%22factory%3Amulti%22%20in%3Abody)

## Requirement and scenario index

| Reference | Planned verification |
| --- | --- |
| B01 | `implement`, `triage`, `architecture`, `product` |
| B02 | `product` |
| B03 | `architecture` |
| B04 | `triage` |
| B05 | `sequence`, `triage`, `architecture`, `product` |
| E01 | `air`, `preflight`, `mvp-accept`, `multi` |
| E02 | `air`, `preflight`, `mvp-accept` |
| E03 | `air`, `preflight`, `implement`, `mvp-accept` |
| E04 | `air`, `preflight`, `recovery`, `mvp-accept`, `multi` |
| E05 | `air`, `github`, `contract`, `mvp-accept` |
| L01 | `contract`, `implement`, `mvp-accept` |
| L02 | `contract`, `implement`, `mvp-accept` |
| L03 | `github`, `contract`, `review`, `mvp-accept` |
| L04 | `contract`, `correction`, `mvp-accept` |
| L05 | `github`, `review`, `correction`, `merge`, `mvp-accept`, `overall` |
| L06 | `github`, `merge`, `mvp-accept`, `sequence`, `overall` |
| P01 | `plan`, `product` |
| P02 | `plan`, `overall` |
| P03 | `plan` |
| P04 | `sequence`, `plan` |
| P05 | `preflight`, `implement`, `sequence`, `plan`, `triage` |
| P06 | `plan`, `overall` |
| P07 | `overall` |
| R01 | `preflight`, `contract`, `implement`, `review`, `correction`, `merge`, `recovery`, `mvp-accept`, `process`, `multi` |
| R02 | `implement`, `merge`, `recovery`, `mvp-accept`, `sequence`, `multi` |
| R03 | `air`, `correction`, `recovery`, `mvp-accept`, `multi` |
| R04 | `correction`, `recovery`, `mvp-accept` |
| R05 | `correction`, `recovery`, `mvp-accept`, `sequence`, `multi` |
| R06 | `air`, `github`, `preflight`, `contract`, `review`, `merge`, `recovery`, `mvp-accept`, `self`, `multi` |
| R07 | `process`, `self` |
| R08 | `process`, `self` |
| V01 | `air`, `preflight`, `mvp-accept` |
| V02 | `air`, `contract`, `mvp-accept` |
| V03 | `sequence`, `plan`, `overall` |
| V04 | `mvp-accept`, `self` |
| V05 | `mvp-accept`, `architecture` |
| AT01 | `air`, `preflight`, `contract`, `mvp-accept` |
| AT02 | `air`, `preflight`, `mvp-accept`, `multi` |
| AT03 | `air`, `recovery`, `mvp-accept`, `multi` |
| AT04 | `triage`, `architecture`, `product` |
| AT05 | `plan`, `overall` |
| AT06 | `sequence`, `plan`, `triage` |
| AT07 | `plan`, `overall` |
| AT08 | `github`, `review`, `correction`, `merge`, `mvp-accept` |
| AT09 | `implement`, `merge`, `recovery`, `mvp-accept` |
| AT10 | `correction`, `recovery`, `mvp-accept` |
| AT11 | `air`, `github`, `contract`, `recovery`, `mvp-accept`, `self`, `multi` |
| AT12 | `process`, `self` |
| AT13 | `mvp-accept`, `self` |
