# `.ui_audit/` vault and `ux_vault.py` reference

## Layout

```text
<repo>/.ui_audit/
├── PROJECT.md                  authored  project profile, references, rule adjustments, project rules
├── 00_Home.md                  generated hub, health summary, priority queue
├── 00_Mindmap.canvas / .md     generated Obsidian canvas, Markmap tree and Mermaid overview
├── 01_Inventory/               generated one note per page/screen
├── 02_Issues/                  generated one note per finding
├── 03_Tracker/                 generated Resolution_Board, Fix_Log, Coverage
├── 04_Rules_And_Divisions/     generated division hubs linking rules to findings
├── 05_Design/                  authored  DESIGN.md, COMPONENTS.md, screens/<slug>.md
├── 06_Evidence/                authored  screenshots cited by findings
├── .state/audit_state.json     source of truth for everything generated
├── .cache/                     scratch: inventories, findings drops, raw captures (git-ignored)
└── .obsidian/                  graph colours and core plugins
```

Generated notes carry `generated_by: ux-vault` in their front matter. `sync` rewrites them and removes generated notes whose page or finding no longer exists. It never rewrites or removes a file without that marker, which is how authored documents and your own notes survive.

The vault's own `.gitignore` excludes only `.cache/`, the lock file and Obsidian workspace state. `init --gitignore` instead adds `.ui_audit/` to the repository's `.gitignore` for a local-only vault.

## Commands

| Command | Purpose |
| --- | --- |
| `init --repo R [--project-name N] [--stack S] [--language L] [--gitignore] [--update] [--force]` | Create the vault, or update its metadata with `--update`. `--force` resets audit state; authored documents are kept. |
| `status --repo R` | Counts by part, severity and evidence, and the page/division pairs with no coverage record. |
| `rules list [--division D] [--part P] [--archetype A] [--strictness S] [--evidence E] [--full] [--repo R]` | Query rules. `--full` prints text and reasons. |
| `rules show ID [--repo R]` | One rule with its text, reason and example. |
| `rules add --repo R --id PRJ-001 --title T --statement S --why W --division D […]` | Register a project rule so findings can cite it. |
| `page add` / `page import --file F [--dedupe] [--update]` / `page list` | Maintain the inventory. |
| `issue add` / `issue import --file F [--dedupe]` / `issue list` / `issue next` / `issue update` | Maintain findings and their resolution. |
| `sync --repo R` | Re-render every generated file and scaffold missing authored ones. Mutating commands sync on their own unless given `--no-sync`, so run it after a batch of `--no-sync` calls or after editing authored documents. |
| `validate --repo R` | Check state invariants, the canvas and every wikilink. |

Exit codes: `0` success; `1` refused (invalid rule, division or part, missing proof, broken link); `2` usage or file error. With `--json`, errors are `{"ok": false, "error": "…"}`.

Every mutating command takes an exclusive lock on `.state/.vault.lock` and writes atomically, so parallel writers are safe. Auditors still write to separate files in `.cache/` and one process imports them, which keeps findings reviewable before they are recorded.

## Page import

```json
{"pages": [{
  "name": "Login",
  "route": "/login",
  "archetypes": ["Auth", "Form/Flow", "Mobile"],
  "frequency": "medium",
  "environment": "both",
  "source_files": ["src/features/auth/LoginPage.tsx"],
  "states": ["default", "loading", "error"],
  "evidence_level": "live-verified",
  "notes": "Entry point for signed-out users"
}]}
```

A page's `evidence_level` is the best evidence anyone has had for that screen so far; raise it with `page import --update` when the screen is later rendered or run. `route` is whatever identifies the screen in navigation: a URL path, a native route or screen class, a window or menu path. Archetypes: `All`, `Consumer/Self-Service`, `Ops/Admin`, `Form/Flow`, `List/Data`, `Detail`, `Auth`, `Onboarding`, `Live/Realtime`, `Media/Files`, `Mobile`, `Multi-Actor`, `AI/Assisted`. `frequency`: `high`, `medium`, `low`. `environment`: `desktop`, `mobile`, `both`. `--dedupe` skips a page whose route is already inventoried.

## Findings import

One file per auditor. `coverage` may be sent with or without `issues`.

```json
{
  "division": "D2",
  "issues": [{
    "page_id": "PG-001",
    "severity": "P1",
    "title": "Password field blocks paste",
    "rules": ["UX-039"],
    "evidence_level": "live-verified",
    "evidence_detail": "src/features/auth/LoginPage.tsx:48 cancels the paste event; confirmed in the running app at 390×844.",
    "screenshots": ["06_Evidence/PG-001_login_paste-blocked.png"],
    "source_files": ["src/features/auth/LoginPage.tsx"],
    "summary": "Password-manager users cannot paste credentials, so they retype or give up.",
    "recommendation": "Remove the paste handler and add the current-password autofill hint.",
    "related_issues": []
  }],
  "coverage": [{
    "page_id": "PG-001",
    "evidence_level": "live-verified",
    "checked": "default, error and loading states at 390×844 and 1440×900, light theme",
    "not_assessed": ["UX-049", "UX-052"],
    "note": "Single test account, so account switching and concurrent edits could not be exercised."
  }]
}
```

- `page_id` is an inventoried `PG-###` or `GLOBAL`.
- `division` on the wrapper applies to every item; an item naming a different one is rejected.
- `part` is inferred from the rules. `GOV-*` findings are `part2-governance` and belong to `D5`.
- `rules` must include a rule the division owns; it may also cite another division's rule when one defect breaks both.
- `related_issues` takes existing `ISS-###` IDs and links one way, from this finding to those. Imports print the new IDs (`added` in `--json`).
- `screenshots` are paths under `06_Evidence/` that already exist.
- `--dedupe` skips a finding with the same page, division, rules and title as an existing one. Titles vary between runs, so on a re-audit give auditors the existing findings and have them report only what is new.
- A coverage record replaces the earlier one for the same page and division. `not_assessed` is for rules that apply to the page but could not be judged with the evidence available. Rules that do not apply, or that were examined and found fine, need no entry. A `GLOBAL` record is optional; `status` counts gaps per inventoried page only.

## Resolution

Statuses: `open`, `in_progress`, `verified`, `deferred`, `wont_fix`.

`issue next` returns the single next finding: `in_progress` before `open`, product before governance, `P0` to `P3`, then ID. `issue update` accepts `--status`, `--severity`, `--note`, `--verification-evidence`, `--verification-level`, `--commit`, `--files-changed`, `--screenshots-add` and `--related-add` (comma-separated), and `--title`, `--summary`, `--evidence-detail` and `--recommendation` to correct a finding's wording. Moving to `verified` requires evidence and a level; leaving `verified` clears them and keeps the history in `03_Tracker/Fix_Log.md`.

## State

`.state/audit_state.json` holds `project`, `counters`, `pages`, `issues`, and optionally `coverage` and `project_rules`. Vaults created before coverage, screenshots and project rules existed load unchanged; the next `sync` adds the authored documents and the coverage note.

## Obsidian

Open `.ui_audit` as a vault. Links are vault-relative wikilinks, the graph is colour-grouped by folder, status and severity, `00_Mindmap.canvas` lays out divisions, pages and findings without overlaps, and `00_Mindmap.md` carries a Markmap tree and a Mermaid overview for readers without plugins.
