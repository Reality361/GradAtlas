"""Check the distribution, local links, fixture index and record contracts."""
import importlib.util
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "graduate-admissions"
SCRIPT = SKILL / "scripts" / "gradatlas.py"
spec = importlib.util.spec_from_file_location("gradatlas", SCRIPT)
cli = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cli)
LINK = re.compile(r"(?<!!)\[[^\]\n]+\]\(([^)\s]+)\)")
FIELDS = {"name", "description", "license", "compatibility", "metadata"}
REQUIRED = ("README.md", "LICENSE", "CHANGELOG.md", "HANDOFF.md", "CONTRIBUTING.md",
            "SECURITY.md", "AGENTS.md", "docs/release-readiness.md", "docs/publication.md",
            ".github/workflows/ci.yml", "evals/cases.json")


def check_skill():
    source = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    if not source.startswith("---\n") or "\n---\n" not in source:
        return ["SKILL.md lacks YAML frontmatter"]
    front, body = source[4:].split("\n---\n", 1)
    fields = dict(re.findall(r"^([a-z-]+):[ \t]*(.*)$", front, re.M))
    errors = []
    if fields.keys() - FIELDS or len(fields) != len(re.findall(r"^[a-z-]+:", front, re.M)):
        errors.append("SKILL.md has an unknown or duplicate top-level key")
    if fields.get("name") != SKILL.name or not re.fullmatch(
        r"[a-z0-9]+(?:-[a-z0-9]+)*", fields.get("name", "")
    ) or len(SKILL.name) > 64:
        errors.append("SKILL.md has an invalid or mismatched name")
    if not 1 <= len(fields.get("description", "")) <= 1024:
        errors.append("SKILL.md description must have 1–1024 characters")
    if len(fields.get("compatibility", "")) > 500:
        errors.append("SKILL.md compatibility is too long")
    if len(source.splitlines()) > 500 or not body.strip():
        errors.append("SKILL.md body is empty or exceeds the distribution line target")
    linked = {target.split("#")[0] for target in LINK.findall(source)}
    for path in (SKILL / "references").glob("*.md"):
        if path.relative_to(SKILL).as_posix() not in linked:
            errors.append(f"Unrouted skill reference: {path.name}")
    return errors


def main():
    errors = [f"Required file missing: {name}" for name in REQUIRED if not (ROOT / name).is_file()]
    errors.extend(check_skill())
    markdown = [path for path in ROOT.glob("*.md")]
    for directory in ("docs", "evals", "skills"):
        markdown.extend((ROOT / directory).rglob("*.md"))
    for path in sorted(markdown):
        for link in LINK.findall(path.read_text(encoding="utf-8")):
            if ":" in link or link.startswith("#"):
                continue
            target = (path.parent / link.split("#")[0]).resolve()
            boundary = SKILL if path.is_relative_to(SKILL) else ROOT
            if not target.is_relative_to(boundary) or not target.exists():
                errors.append(f"{path.relative_to(ROOT)}: unavailable or out-of-scope link {link}")
    for kind in cli.KINDS:
        fixture = ROOT / "evals" / "fixtures" / f"{kind}.json"
        try:
            errors.extend(f"{fixture.name}: {err}" for err in cli.validate(kind, cli.read_json(fixture)))
        except (ValueError, OSError) as error:
            errors.append(f"{fixture.name}: {error}")
    if (ROOT / "evals/cases.json").is_file():
        cases = json.loads((ROOT / "evals/cases.json").read_text(encoding="utf-8"))
        ids = {case["id"] for case in cases}
        if len(ids) != len(cases) or {case["activation"] for case in cases} != {"positive", "negative", "ambiguous"}:
            errors.append("Evaluation IDs must be unique and all activation groups must be present")
        for case in cases:
            fixture = case.get("fixture")
            if fixture and fixture not in {f"{kind}.json" for kind in cli.KINDS}:
                errors.append(f"Evaluation {case['id']}: unknown fixture {fixture}")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"PASS: skill metadata, {len(markdown)} Markdown files, {len(cli.KINDS)} record fixtures, and evaluation index")
    return 0


if __name__ == "__main__":
    sys.exit(main())
