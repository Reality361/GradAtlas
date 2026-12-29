# Batched GitHub publication

Repository: `Reality361/GradAtlas`  
Version: `v0.1.0`  
Description: An evidence-driven Agent Skill for global graduate admissions intelligence, program discovery, eligibility verification, strategic comparison, and application lifecycle management.  
Topics: `agent-skills`, `ai-agents`, `graduate-admissions`, `masters-admissions`, `study-abroad`, `higher-education`, `decision-support`, `academic-planning`, `information-retrieval`, `source-verification`, `knowledge-engineering`, `international-education`, `local-first`, `llm`, `open-source`

The handoff starts on local `main` with no commits or remote. Run each block only if its files remain uncommitted. Review both the names and staged content before each commit. In PowerShell, stop and review any nonzero exit code.

## 1. Foundation and license

```powershell
Set-Location -LiteralPath 'C:\GitHub\GradAtlas'
git status --short --branch
git add -- AGENTS.md LICENSE .gitignore .gitattributes
git diff --cached --name-status
git diff --cached
git diff --cached --check
git commit -m 'Initialize GradAtlas and license the project'
```

## 2. Skill and reusable resources

```powershell
git add -- skills/graduate-admissions/SKILL.md skills/graduate-admissions/references skills/graduate-admissions/assets
git diff --cached --name-status
git diff --cached
git diff --cached --check
python -m json.tool skills/graduate-admissions/assets/schemas/program.json | Out-Null
git commit -m 'Add graduate admissions skill, workflows and record formats'
```

## 3. Offline utilities and evaluations

```powershell
git add -- skills/graduate-admissions/scripts tools tests evals/README.md evals/cases.json evals/fixtures
git diff --cached --name-status
git diff --cached
git diff --cached --check
python -m unittest discover -s tests -v
git commit -m 'Add offline admissions analysis and synthetic evaluation cases'
```

## 4. Documentation, CI and release readiness

```powershell
git add -- README.md CHANGELOG.md CONTRIBUTING.md SECURITY.md HANDOFF.md PROGRESS.md docs .github evals/results
git diff --cached --name-status
git diff --cached
git diff --cached --check
python tools/validate.py
python -m unittest discover -s tests -v
git commit -m 'Document installation and prepare the GradAtlas 0.1.0 release'
git status --short --branch
git log --oneline -4
```

## Publish using the owner account

Review repository visibility, commit author details and the complete tracked file list. With GitHub CLI signed in as Reality361, these commands create a public repository, push local history, and add the Topics. If the repository already exists, verify that its history is compatible and add its URL as the remote before pushing. Wait for successful GitHub Actions checks before tagging the verified revision.

```powershell
gh auth status
gh repo create Reality361/GradAtlas --public --source . --remote origin --push --description 'An evidence-driven Agent Skill for global graduate admissions intelligence, program discovery, eligibility verification, strategic comparison, and application lifecycle management.'
$gradTopics = @('agent-skills','ai-agents','graduate-admissions','masters-admissions','study-abroad','higher-education','decision-support','academic-planning','information-retrieval','source-verification','knowledge-engineering','international-education','local-first','llm','open-source')
$gradTopicArgs = foreach ($topic in $gradTopics) { '--add-topic'; $topic }
gh repo edit Reality361/GradAtlas @gradTopicArgs
gh run list --repo Reality361/GradAtlas --branch main
# After verifying the successful run matches the intended revision:
git tag -a v0.1.0 -m 'GradAtlas v0.1.0'
git push origin v0.1.0
gh release create v0.1.0 --repo Reality361/GradAtlas --verify-tag --title 'GradAtlas v0.1.0' --notes-file CHANGELOG.md
```
