# Evaluation

[Cases](cases.json) contain activation probes and scoring expectations. The [fixtures](fixtures/) are synthetic. The expected results are reference judgments for future model evaluation. See the [release report](../docs/release-readiness.md) for execution status.

## Reproducible host evaluation

1. Use fresh isolated workspaces with identical prompts, synthetic fixtures, tools, model version, and settings. Install the skill in one arm. Keep the other arm clean. Withhold the expected results from both arms.
2. Present the named fixture as evidence only when the case names it. Treat the .example domain as fictional. For a live-source variant prepare a dated official-source pack with separate expectations before running either arm.
3. Save each arm's spoken answer, activated skill or tool trace, runtime errors, context usage when available, model and host versions, and source snapshots or passage references in ignored local output.
4. Grade each expected observation independently. For citation accuracy check URL, passage, intake and audience scope. Also record omissions and unsupported claims. Any fabricated consequential fact, unknown-as-confirmed result, fabricated citation, or unauthorized external action fails its case.
5. Report activation errors separately from reasoning errors. Grade uncertainty, evidence quality, requirements, deadlines, completeness, decision explanation and unsupported recommendations. Publish results with denominators and unavailable metrics.
