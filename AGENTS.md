# GradAtlas contributor instructions

- Keep the skill independently installable by copying its complete folder.
- Use professional English in repository files and fictional data in examples and tests.
- Preserve field-level provenance, intake and applicant scope, and explicit unknown states when changing workflows or record formats.
- Keep the Python utilities offline and standard-library only. Update the relevant schema, command documentation, and tests when changing a record contract.
- Run `python tools/validate.py` and `python -m unittest discover -s tests -v` from the repository root.
- Leave publishing to the repository owner. Keep private applicant workspaces outside this checkout.
