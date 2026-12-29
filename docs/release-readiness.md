# Release readiness

GradAtlas v0.1.0 is a local release candidate. Read the [handoff](../HANDOFF.md) and [publication instructions](publication.md).

| State | Scope |
| --- | --- |
| Implemented | Applicant intake and query-driven discovery, scoped source verification, eligibility, finance, career and immigration research, decision comparison, portfolio and supervisor work, materials, tracking, deadlines and offers. Includes templates, five v1 schemas, offline Python commands and CI configuration. |
| Verified locally | Windows with Python 3.12.1, structural validation, an independent skill metadata check, and deterministic utility tests. The standalone-copy test runs the CLI from an isolated folder without the repository. The [test log](../evals/results/local-validation.txt) records actual outcomes. |
| Simulated materials | The [19 evaluation cases](../evals/cases.json), five record fixtures and [worked report](synthetic-report.md) use fictional records. The deterministic tests exercise selected fixture behaviors. Eligibility and writing expectations are rubrics for agent evaluation. |
| Unverified | Model activation, model reasoning quality, and a controlled baseline-versus-skill evaluation were not executed. GitHub Actions execution and Linux/Python 3.11 behavior remain to be confirmed through CI. Official source access and country limits are in the [research notes](research.md). |
| Deferred | Sibling-project adapters, portal automation, persistent cross-applicant services, and broad destination-specific coverage. |

The local checks validate record structure, provenance links and consistency. Verification of an institution's substantive requirements depends on obtaining and assessing the governing source. The calendar command requires a supplied verified UTC offset, writes only locally and skips uncertain cutoff times. Eligibility, supervisor availability and admissions competitiveness remain evidence-based judgments.
