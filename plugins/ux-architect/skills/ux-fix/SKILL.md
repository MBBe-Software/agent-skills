---
name: ux-fix
description: Fix open findings from a project's .ui_audit/ tracker at their cause, verify each fix and record the proof. Use when the user asks to fix, resolve or work through UX audit findings. It changes product code and commits verified fixes, so it does not run on an audit or review request alone.
---

# UX fix

Work through the findings recorded in `<repo>/.ui_audit/` until the ones in scope are fixed and proven fixed, or are parked with a stated reason. A finding is done when the defect is gone for the user, you have seen it gone at the best evidence level available, and the tracker says how.

This skill depends on `ux-core`, installed beside it at `../ux-core` (`<core>` below). If that directory is missing, the plugin was installed in part: say so and stop, rather than working from remembered rules or a hand-made vault. [`<core>/SKILL.md`](../ux-core/SKILL.md) explains the vault and what the CLI enforces; [`<core>/references/vault.md`](../ux-core/references/vault.md) has the CLI flags. Read [`<core>/references/constitution.md`](../ux-core/references/constitution.md) for the trade-off order, `M2` and the evidence levels. If there is no vault yet, there is nothing to fix: say so and offer `ux-audit`.

## Before changing anything

- Read `.ui_audit/PROJECT.md`: its working agreements say how changes land in this project (branch, commit style, required checks, things not to touch), and its rule adjustments may already settle a finding.
- Run `python3 <core>/scripts/ux_vault.py validate --repo <repo>` so you start from a consistent tracker.
- Look at `git status`. Changes that were already there belong to the user: leave them out of your commits and do not revert them.
- Settle the scope from the request (a severity, a page, a division, specific IDs). With none given, take product findings from `P0` down, and governance findings after them or when asked.

## Choosing and claiming work

`python3 <core>/scripts/ux_vault.py issue next --repo <repo> [filters] --json` returns the next finding by priority, resuming anything left `in_progress`. Mark the one you take `in_progress`, so an interrupted run or a parallel agent can see it is claimed. Read its note, its page, the cited files and the rule with its reason; the reason tells you what the fix has to achieve.

Findings that share a cause are one piece of work. When several come from the same component or token, fix them together and verify each.

## Fixing

- **Fix the cause.** A defect in a shared component, token or helper is fixed there, so every screen using it gets the fix and no local variant is left behind (`GOV-005`). A defect in one screen's structure, copy or data handling is fixed in that feature only.
- **Change no more than the finding requires.** `M2` applies to fixes too: adding a dialog, a wizard or a tooltip the finding did not call for creates the next finding.
- **Hold the trade-off order.** A fix that makes a screen cleaner by removing a warning, a label or a focus indicator is a regression.
- **Leave existing tests meaningful.** Never weaken, skip or delete a test to get a pass; a test that was right and now fails is telling you the fix is wrong. Add a test where one would have caught the defect.
- **Keep the contract true.** If the fix changes what a screen contract in `.ui_audit/05_Design/` describes, update the contract in the same change (`GOV-003`).
- **Do not invent data or behaviour** to make a screen look fixed (`UX-055`). If the fix needs something the backend does not provide, that is a blocker; see below.

## Verifying

Run the repository's own checks for what you touched (tests, types, lint, build). Then confirm the fix the way the defect would be experienced:

| Level you record | What you did |
| --- | --- |
| `live-verified` | Ran the product and exercised the exact failure and its recovery, at the sizes and themes the finding concerns. |
| `visual-only` | Looked at fresh renders of the fixed states, without operating them. |
| `static-code` | Checks pass and you inspected the changed code; nothing was rendered. Say why not. |

Aim for the level the rule needs: a `render` or `interaction` rule fixed and checked only in code is a `static-code` verification, and the tracker should say so, so that someone can look later. Record what you ran and what you saw, not that it "works". When you verified with a screenshot, save it under `.ui_audit/06_Evidence/` and attach it with `--screenshots-add`.

Never record a level you did not reach, and never mark a finding `verified` while a check is failing or unrun. The whole value of the tracker is that `verified` can be believed.

## Closing

```bash
python3 <core>/scripts/ux_vault.py issue update --repo <repo> --id <ISS-ID> --status verified \
  --verification-evidence "<checks run, what was exercised, what was seen>" \
  --verification-level <live-verified|visual-only|static-code> \
  --commit <sha> --files-changed "<comma-separated paths>"
```

When a finding cannot be fixed safely now (a missing API field, a third-party constraint, a product decision only the owner can make), set `--status deferred` with a note stating the blocker and exactly what would unblock it, then move on to the next independent finding. Use `wont_fix` only when the user has decided against the fix; record the decision and its reason in `PROJECT.md` under rule adjustments so the next audit does not raise it again.

## Commits

A request to fix findings covers committing them, unless the user or the repository's instructions say otherwise:

- One commit per finding, containing only the files changed for it, so history and `03_Tracker/Fix_Log.md` map one to one. A shared-cause fix that closes several findings is one commit cited by each.
- Follow the project's commit convention. Without one: `fix(ux): <what changed> (<ISS-ID>)` for product findings and `chore(ux-gov): … (<ISS-ID>)` for governance.
- Commit the tracker update (`.ui_audit/`) separately, per finding or once at the end, and only when the vault is tracked in this repository.
- Stay on the current branch unless told otherwise. Do not push, open pull requests, amend or rewrite existing commits; none of that is implied by a request to fix.
- If the folder is not a git repository, skip commits, leave `--commit` empty and say so in the summary.

## Finishing

Run `sync` and `validate`, then report: the findings fixed (ID, severity, verification level, commit), those deferred and what unblocks each, what remains open in scope, and any verification that fell short of what the rule needs. Link `.ui_audit/03_Tracker/Fix_Log.md`.
