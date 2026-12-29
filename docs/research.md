# Research and design notes

Public source probes were run on 2026-12-30 as reported by the local research command. The [probe record](../evals/results/source-probes.json) preserves HTTP outcomes and destination URLs. This sample maps evidence authorities and lookup patterns. It does not certify current intake-specific requirements or rank destinations.

## Agent Skills and installation

- The open specification describes a self-contained folder, YAML metadata, Markdown instructions, and selective use of linked resources. The published site hit a local TLS error, while the maintainers' source file was accessible and reviewed. [Specification](https://agentskills.io/specification) · [Specification source](https://raw.githubusercontent.com/agentskills/agentskills/main/docs/specification.mdx)
- Anthropic's repository README provides examples of self-contained skills and the two required frontmatter fields. The Claude Code installation documentation could not be confirmed from this environment. [Anthropic examples](https://raw.githubusercontent.com/anthropics/skills/main/README.md)
- OpenAI's installation page documented project and user-level .agents/skills discovery. The [README](../README.md) provides the project-level copy command. Documentation was inspected and the standalone copy was locally exercised. Actual model activation is reported separately. [Codex skill documentation](https://learn.chatgpt.com/docs/build-skills)
- OpenAI's evaluation walkthrough demonstrates fresh workspaces, observable checks and separate evaluations of tasks and tool behavior. GradAtlas applies that pattern to baseline and skill-enabled arms. [Evaluation walkthrough](https://developers.openai.com/blog/eval-skills)
- Calendar export follows iCalendar using UTC timed events, stable identifiers, text escapes and CRLF line folding. [RFC 5545](https://www.rfc-editor.org/info/rfc5545/)

## Representative admissions systems

| Destination | Official research starting point and observation |
| --- | --- |
| Canada | UBC graduate eligibility is a starting point for qualification and program checks. Canadian post-study work must be checked separately with IRCC. Both IRCC probes timed out. [UBC eligibility](https://www.grad.ubc.ca/prospective-students/application-admission/check-your-eligibility) · [IRCC](https://www.canada.ca/en/immigration-refugees-citizenship/services/study-canada/work/after-graduation/eligibility.html) |
| United States | Stanford places education eligibility and English proficiency under Graduate Admissions. Start with the institution-wide layer and verify the departmental or program layer for the actual rule. [Stanford eligibility](https://gradadmissions.stanford.edu/apply/eligibility) |
| United Kingdom | Edinburgh separates taught and research routes in its postgraduate application guidance. GOV.UK puts eligible course and permission conditions under a separate Graduate visa authority. The Oxford course page returned HTTP 403. [Edinburgh entry requirements](https://study.ed.ac.uk/postgraduate/applying/entry-requirements) · [Graduate visa](https://www.gov.uk/graduate-visa) |
| Ireland | Trinity and UCD candidate pages did not provide accessible requirements. Use the program's current prospectus, institutional entry requirements and applicant-country qualifications page. [Trinity](https://www.tcd.ie/study/international/how-to-apply/entry-requirements/) · [UCD](https://www.ucd.ie/graduateadmissions/admissions/entryrequirements/) |
| Singapore | NTU's coursework entry point was accessible. Determine coursework versus research admission first, then open the school or degree page for actual criteria. A seed NUS Computing URL returned HTTP 404. [NTU coursework admissions](https://www.ntu.edu.sg/admissions/graduate/cwadmissionguide) |
| Australia | The Melbourne course page hit a TLS error, StudyAssist timed out and the ANU alternate returned an error page. Obtain the current university handbook and international fee schedule, then verify immigration separately. [Melbourne course entry](https://study.unimelb.edu.au/find/courses/graduate/master-of-computer-science/entry-requirements/) · [StudyAssist](https://www.studyassist.gov.au/financial-and-study-support/international-students) |
| New Zealand | Auckland's MSc page leads to programme entry requirements and scholarship and fee resources. Verify which degree structure and intake govern before using those sections. [Auckland MSc](https://www.auckland.ac.nz/en/study/study-options/find-a-study-option/master-of-science-msc.html) |
| Germany | uni-assist explains the application process and directs users to university admission checks. Verify whether the program uses uni-assist or direct application and who issues each decision. [uni-assist](https://www.uni-assist.de/en/how-to-apply/) |
| Netherlands | Study in NL identifies the institution and programme as the admissions authority and points to diploma evaluation. Verify the target institution's implementation of recognition guidance. [Study in NL](https://www.studyinnl.org/plan-your-stay/admission-requirements) |

EduCanada distinguishes scholarships for Canadian and international applicants. Canada's Job Bank organizes outlooks by occupation and geography. Use these as discovery or context and verify award terms and actual program outcomes independently. [EduCanada scholarships](https://www.educanada.ca/scholarships-bourses/index.aspx?lang=eng) · [Job Bank](https://www.jobbank.gc.ca/trend-analysis)

## Architecture decisions

- Versioned JSON, linked Markdown and optional standard-library Python keep the installed folder independent of repositories, APIs and services. A specific condition or judgment still needs institutional evidence and human review.
- The cost and ranking commands process assumptions chosen by the applicant or agent. The language, credential, supervisor and immigration guides avoid compressing unlike rules into artificial admission scores.
- Source freshness depends on the decision and lifecycle, so rechecks use explicit dates and triggers. A maintained destination requirements database is outside this release.
- Related project integrations were deferred. GradAtlas exposes portable files and makes no product-specific interoperability claim.
