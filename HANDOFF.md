# GradAtlas handoff

Release candidate v0.1.0 is a standalone graduate-admissions skill. Start with the [README](README.md), then copy the complete [skill directory](skills/graduate-admissions/) into the relevant host skill location. Keep applicant workspaces outside the checkout.

Run `python tools/validate.py` and `python -m unittest discover -s tests -v` from the root. For a walkthrough, read the [synthetic report](docs/synthetic-report.md). Use [release readiness](docs/release-readiness.md) to distinguish the local checks from host and CI verification.

The [publication plan](docs/publication.md) provides the staged review and commit commands, GitHub description, topics and owner-run publication steps. A verified installation archive is available in the ignored local dist folder. The source skill folder remains the tracked distribution. Model activation and baseline-versus-skill evaluation can be run using the [evaluation protocol](evals/README.md).
