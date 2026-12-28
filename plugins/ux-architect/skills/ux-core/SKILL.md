---
name: ux-core
description: Shared foundation of the ux-architect skills - the 116-rule UX Constitution (every rule with its reason) and ux_vault.py, the CLI that owns a project's .ui_audit/ vault. Use to look up or register a rule, or to read, update or validate .ui_audit/ directly. ux-audit, ux-fix and ux-design load it first.
---

# UX core: rules and vault

This skill holds what the other ux-architect skills share: the rules, the judgment for applying them, and the tool that keeps a project's audit record consistent. It is installed with them as one plugin. From another ux-architect skill, this directory is `../ux-core` relative to that skill's own directory; below, `<core>` means this directory.

If `<core>/scripts/ux_vault.py` cannot be found, the plugin was installed in part. Say so and ask for the whole plugin rather than maintaining a vault by hand, because hand-written state will not survive the next sync.

## The rules

[references/constitution.md](references/constitution.md) explains how to apply the rules: what takes precedence, the trade-off order, the three calibration rules, archetypes, severity and evidence. Read it once per task. The rules themselves are in [references/rules/](references/rules/), one file per division, each rule with its reason and the weakest evidence that settles it. Load the divisions the task needs.

```bash
python3 <core>/scripts/ux_vault.py rules list --archetype "Form/Flow" --full   # rule text and reasons
python3 <core>/scripts/ux_vault.py rules show UX-039
python3 <core>/scripts/ux_vault.py rules list --evidence render                # rules that need a rendered screen
```

Add `--repo <repo>` to include the project's own rules.

## The project comes first

Every project with a vault has `.ui_audit/PROJECT.md`: who the users are, which platforms and sizes matter, how to run the UI, which documents govern design, which constitution rules the project has adjusted and why, and any rules of its own. Read it before any audit, fix or design work, follow the documents it references, and treat what it says as overriding the constitution. It is the only place the project's own decisions are recorded, so skipping it means re-arguing them.

When the user gives you a new project decision, a reference document or an extra rule, write it into `PROJECT.md` so the next run knows. A project rule gets an ID and is registered once so findings can cite it:

```bash
python3 <core>/scripts/ux_vault.py rules add --repo <repo> --id PRJ-001 --division D4 \
  --title "Prices always show VAT status" \
  --statement "Every price states whether VAT is included." \
  --why "B2B and B2C customers read the same pages and the difference is 20%."
```

## The vault

`<repo>/.ui_audit/` is an Obsidian-compatible folder holding two kinds of files.

**Generated from state: change through the CLI only.** `.state/audit_state.json` is the source; `00_Home.md`, the mindmaps, `01_Inventory/`, `02_Issues/`, `03_Tracker/` and `04_Rules_And_Divisions/` are rendered from it. A hand edit to any of these is overwritten by the next sync and can leave links pointing nowhere.

**Written by people and agents: edit directly.** `PROJECT.md`, `05_Design/` (the design contract, component catalog and screen contracts) and `06_Evidence/` (screenshots cited by findings). The CLI creates the first three files from templates when they are missing and never touches them again.

If the project already keeps a design contract or component catalog somewhere else, leave it there and point to it from `PROJECT.md`. Moving a document other people and tools depend on breaks their references for no gain.

```bash
python3 <core>/scripts/ux_vault.py init --repo <repo> --project-name "<name>" --stack "<stack>" --language <en|tr|…>
python3 <core>/scripts/ux_vault.py status --repo <repo>
python3 <core>/scripts/ux_vault.py page import  --repo <repo> --file <pages.json> --dedupe
python3 <core>/scripts/ux_vault.py issue import --repo <repo> --file <findings.json> --dedupe
python3 <core>/scripts/ux_vault.py issue next   --repo <repo> [--part …] [--max-severity …] [--division …] [--page …]
python3 <core>/scripts/ux_vault.py issue update --repo <repo> --id ISS-001 --status verified \
  --verification-evidence "<what was run and seen>" --verification-level live-verified
python3 <core>/scripts/ux_vault.py sync --repo <repo> && python3 <core>/scripts/ux_vault.py validate --repo <repo>
```

Every command takes `--json`. Schemas, flags and exit codes are in [references/vault.md](references/vault.md). The CLI is written for Python 3.10 or newer and uses only the standard library.

## What the CLI enforces, and why

- **A finding cites at least one rule its division owns.** One owner per rule is what stops the same defect being filed five times.
- **Product (`UX-*`) and governance (`GOV-*`) rules never share a finding.** They answer different questions and are reported separately.
- **A finding has concrete evidence, an impact and a recommendation.** Without them it cannot be checked or acted on.
- **A cited screenshot exists under `06_Evidence/`.** A note that embeds a missing image is evidence nobody can see.
- **`verified` needs written proof and an explicit verification level, and reopening clears both.** The level is never inherited from how the defect was found: a defect seen live and fixed only in code has not been seen fixed.
- **`validate` fails on broken links or state.** Finish any work that changed the vault with `sync` and `validate`, so the next reader inherits a vault that opens cleanly.

The vault is meant to be committed with the repository: the tracker history and the design documents are project knowledge the team shares. Pass `--gitignore` to `init` when the user wants it kept local. Recording findings does not by itself authorize committing anything; that belongs to the task you were given.
