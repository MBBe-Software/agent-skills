# Project profile — {{project_name}}

This file is written by people and agents, never regenerated. The ux-architect skills read it before every audit, fix or design run, and what it says overrides the constitution for this project. Fill in what is known, delete the hints, and keep it current.

## Product and users

Not recorded yet. Describe who uses the product, what they come to do, how often, and on what devices. Screen frequency and environment in the inventory are judged against this.

## Platforms and how to see the UI

Not recorded yet. List the platforms and form factors the product ships on, the sizes, themes and locales worth capturing, how to run the app or its component catalog, and any test accounts or seed data (never secrets).

## Reference documents

Documents that govern design and UX in this project. Skills read the ones relevant to the task.

| Document | Location | Governs |
| --- | --- | --- |
| Design contract | `05_Design/DESIGN.md` | Visual direction, tokens, screen contracts |
| Component catalog | `05_Design/COMPONENTS.md` | Reusable components and their layering |

Add brand guidelines, accessibility policy, content style guide, platform guidelines or anything else that should be honoured. If the design contract or component catalog lives outside `.ui_audit/`, change its location here.

## Rule adjustments

Constitution rules this project waives, tightens or reinterprets. An adjustment needs a reason, so a later reader can tell whether it still holds.

| Rule | Adjustment | Reason |
| --- | --- | --- |

## Project rules

Rules that exist only in this project. Give each an ID `PRJ-001`, `PRJ-002`…, the rule and why it exists, then register it once with `ux_vault.py rules add` so findings can cite it.

None yet.

## Scope and working agreements

Not recorded yet. Note areas excluded from audits, and how fixes should land here: branch, commit style, checks that must pass, files or systems that must not be touched.
