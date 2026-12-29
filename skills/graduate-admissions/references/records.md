# Portable records and offline commands

Copy the complete skill folder so the CLI and [schemas](../assets/schemas/) remain together. Private files live in an applicant-owned directory. The JSON Schema 2020-12 contracts describe applicant, program, cost, comparison and tracker records. Set schema_version to 1. Preserve unknown values with JSON null.

| Record | Conventions |
| --- | --- |
| Applicant | Use an opaque identifier. Keep confirmed facts, preferences and assumptions separate. Preserve original academic units. |
| Program | Use a distinct identifier per scoped offering and intake. Attach evidence IDs to every known claim. Record conflicting sources separately. |
| Cost | Use a common currency and horizon. Each dated rate multiplies original currency into the target. Include applicable unknown line items with null amounts or quantities. Use one unit for program and one-time items. |
| Comparison | Use anchored 0–100 scores with higher values preferred. Criterion order defines lexicographic priority. A check is true, false or null. A score is a number or null. A scenario varies all supplied weights. Record score provenance in the [comparison worksheet](../assets/program-comparison.md). |
| Tracker | Component states are independent of application status. Deadline IDs and their dependencies belong to one application. Retain the original zone label, clock time and verified offset when known. |

Run from the skill folder or pass the full script path.

```text
python scripts/gradatlas.py validate program path/to/program.json
python scripts/gradatlas.py cost path/to/cost.json
python scripts/gradatlas.py compare path/to/comparison.json
python scripts/gradatlas.py audit path/to/program.json --as-of 2027-01-10
python scripts/gradatlas.py calendar path/to/tracker.json --output deadlines.ics
```

The validator checks local consistency. Source truth and score provenance require review. Audit surfaces unresolved states and date triggers. Money and weighted scores are returned as decimal strings. Calendar converts complete official deadlines into UTC using the supplied offset, reports uncertain items omitted from the file, and refuses to overwrite. The user or host must check the offset against the original local deadline and named zone before entering it.
