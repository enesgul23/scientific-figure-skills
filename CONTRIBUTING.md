# Contributing

Thank you for improving Scientific Figure Skills. The repository ships two
platform packages that share one core: `claude-code/` and `codex/`. A change to
the shared core (workflows, protocols, references, scripts, assets, templates)
must be applied to both packages; see "Platform Packages" in the README.

## Development Rules

- Keep the project skill-only. Do not add a web app, service backend, or hosted dependency.
- Root discovery must remain `<platform>/skills/scientific-figure-suite/SKILL.md`.
- Internal workflows must use `WORKFLOW.md`, not nested `SKILL.md`.
- Project memory must stay project-local under `.claude/scientific-figure-memory/` (Claude Code) or `.codex/scientific-figure-memory/` (Codex); do not store private memory inside the installed skill.
- Journal requirements may be marked `VERIFIED` only from current official or user-provided guidance.
- Library selection is plan-only. Do not add scripts that silently install packages.
- External data acquisition is plan-only unless the user explicitly approves download with complete provenance.

## Validation

Run this before opening a pull request:

```bash
python claude-code/quick_validate.py
python codex/quick_validate.py
```

The validation suite checks structure, schemas, memory migration, renderer
registry smoke tests, dependency planning, and external data planning.

## Pull Request Checklist

- The change preserves the scientific priority: truth > reproducibility > interpretability > journal compliance > visual elegance > novelty.
- New command aliases are listed in `SKILL.md`, `manifest.json`, and `MODE_REGISTRY.md`.
- New artifact shapes include a schema or documented contract.
- New runtime behavior is covered by both `quick_validate.py` scripts.
- New Claude Code command aliases also get a `claude-code/claude-commands/fig/<name>.md` entry.
- No `__pycache__`, local memory, generated outputs, or private data are committed.
