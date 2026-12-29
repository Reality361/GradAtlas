# GradAtlas

**Graduate admissions research and application planning, with field-level evidence.**

GradAtlas is an Agent Skill for researching graduate programs, checking published requirements, comparing costs and offers, and managing application work. The agent can answer a single deadline or eligibility question or help plan a full international application.

```mermaid
flowchart LR
  A[Applicant goals and constraints] --> B[Program and supervisor discovery]
  B --> C[Official source verification]
  C --> D[Eligibility and decision comparison]
  D --> E[Portfolio and application tracking]
  E --> F[Offer and funding decision]
  D --> C
  F --> C
  classDef research fill:#365B78,color:#fff,stroke:#365B78
  classDef decision fill:#237A6B,color:#fff,stroke:#237A6B
  classDef operations fill:#536475,color:#fff,stroke:#536475
  class B,C research
  class D,F decision
  class A,E operations
```

## Install

[Codex build-skills documentation](https://learn.chatgpt.com/docs/build-skills) identifies `.agents/skills` for project and personal discovery. To install for a private application workspace on Windows, run this from the GradAtlas checkout and point the first path at the workspace where you will run Codex.

```powershell
$workspace = 'C:\Applications\graduate-applications'
$skillsDir = Join-Path $workspace '.agents\skills'
$installDir = Join-Path $skillsDir 'graduate-admissions'
if (Test-Path -LiteralPath $installDir) { throw "Review the existing skill installation before replacing it." }
New-Item -ItemType Directory -Force -Path $skillsDir | Out-Null
Copy-Item -LiteralPath '.\skills\graduate-admissions' -Destination $skillsDir -Recurse
Set-Location -LiteralPath $workspace
```

Start Codex in that workspace. Choose `graduate-admissions` in the skill selector or use `$graduate-admissions` where explicit skill mentions are supported. If discovery was already active, start a new session. A personal install can use the documented user-level `.agents/skills` directory. The standalone copy includes instructions, references, templates, and Python utilities. Python is optional for research and drafting.

GradAtlas uses the [Agent Skills specification](https://agentskills.io/specification). [Host installation evidence and limitations](docs/research.md) describe what was verified. An agent that can read local files can also use the [entrypoint](skills/graduate-admissions/SKILL.md) explicitly and open its linked references. Follow the host's access settings for current research and private files.

## Try it

- “Find thesis-based computing master's programs in Canada for Fall 2027. Separate verified requirements from open questions and check whether a supervisor is required before applying.”
- “Check this applicant's IELTS component scores, exemption evidence and unfinished prerequisite against the supplied program requirements.”
- “Compare these offers in CAD. Count signed funding, show the gap due to missing housing costs, and explain how the decision changes if cost matters more.”
- “Build an application checklist. The form is complete and I paid the fee, but I have no submission receipt.”

The [sample report](docs/synthetic-report.md) shows the expected evidence and decision outputs. The [case suite](evals/cases.json) includes synthetic fixtures and grading expectations.

## How results are constructed

- **Evidence.** Consequential facts carry the authority, scoped intake and audience, source URL, supporting passage and date. Conflicting or stale sources remain visible. See the [evidence and freshness guide](skills/graduate-admissions/references/evidence.md).
- **Eligibility.** Compare applicable rules with original grades, individual test scores, validity requirements and documentary evidence. Reserve confirmed judgments for verified rules and keep pending requirements visible. See the [eligibility worksheet](skills/graduate-admissions/assets/eligibility-report.md).
- **Decisions.** Apply hard constraints, normalize costs, separate award guarantees, and compare applicant-defined scores with common denominators. Show gaps, sensitivity and trade-offs. See the [decision workflow](skills/graduate-admissions/references/decisions.md).
- **Operations.** Trace independent document, funding and submission milestones through evidence of submission and offer deadlines. Draft from the applicant's real facts. See the [application checklist](skills/graduate-admissions/assets/application-checklist.md).

## Verify locally

Python 3.11+ uses the standard library only.

```powershell
python tools/validate.py
python -m unittest discover -s tests -v
python skills/graduate-admissions/scripts/gradatlas.py compare evals/fixtures/comparison.json
python skills/graduate-admissions/scripts/gradatlas.py cost evals/fixtures/cost.json
```

See [portable records and commands](skills/graduate-admissions/references/records.md) for schema validation, source audits and local calendar export. The [release report](docs/release-readiness.md) records actual checks and outstanding evaluations.

Keep real applicant data in a private workspace. The utility commands operate on local files. When an agent accesses a network tool, use the provider's data controls and avoid sending identifying records as search input. See [security](SECURITY.md), [contribution instructions](CONTRIBUTING.md) or the [handoff](HANDOFF.md). GradAtlas is distributed under the [MIT license](LICENSE).
