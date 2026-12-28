---
name: ux-design
description: Design a screen, flow or redesign before it is built - write a concrete screen contract and component plan under .ui_audit/05_Design/, applying the UX Constitution and the project's own rules. Use when designing or specifying UI ahead of implementation, or when writing or reviewing a project's design contract and component catalog.
---

# UX design

Decide how a screen works before code decides it by accident. The output is a screen contract specific enough that two people would build the same screen from it and an auditor could check the result against it, plus any additions the design contract and component catalog need.

This skill depends on `ux-core`, installed beside it at `../ux-core` (`<core>` below). If that directory is missing, the plugin was installed in part: say so and stop, rather than working from remembered rules or a hand-made vault. [`<core>/SKILL.md`](../ux-core/SKILL.md) explains the vault and how project rules are registered. Read [`<core>/references/constitution.md`](../ux-core/references/constitution.md) first.

## Where design documents live

Everything this skill writes goes under the project's vault, so design decisions sit beside the audit record that will later be checked against them:

- `.ui_audit/05_Design/DESIGN.md`: visual direction, semantic tokens, and an index of screen contracts.
- `.ui_audit/05_Design/COMPONENTS.md`: reusable components and their layering.
- `.ui_audit/05_Design/screens/<slug>.md`: one contract per screen or flow.

Run `python3 <core>/scripts/ux_vault.py init --repo <repo> …` if the vault does not exist; it scaffolds these. They are yours to write: the CLI never regenerates them.

Read `.ui_audit/PROJECT.md` before designing. It names the documents that govern design here (brand, content style, accessibility policy, platform guidelines), the constitution rules the project has adjusted, and its own rules. If it says the design contract or component catalog lives elsewhere, read and extend it there and add only the screen contract and a pointer in the vault. If the user gives you a new rule or reference while you work, record it in `PROJECT.md`.

## What to settle

Look at the product first: existing screens, tokens, shared components, vocabulary, working language. A design that ignores what exists creates a second system.

Then work out the following. The order is a suggestion; every item needs an answer.

- **The one job** this screen does (`UX-001`). If you find two, design two screens.
- **Who, how often, where** (`M1`), and the archetypes that follow. This picks the rules: `python3 <core>/scripts/ux_vault.py rules list --archetype "<archetype>" --full --repo <repo>` returns each applicable rule with its reason. Read the reasons; they tell you what the screen has to achieve, which is more useful than a list of things to avoid.
- **How users arrive and leave** (`M3`): what they clicked, what they already told the product, what state survives navigation, where they go next.
- **What is on screen first**, in real content: the heading, the primary content, the single primary action, the secondary ones.
- **Every state**, with its actual copy: loading, first-use empty, no results, error, stale, partial, offline, restricted. States left undesigned are the ones that ship broken.
- **Interaction and safety**: entry pattern, validation, what is undoable and what is confirmed, what happens to unsaved work, what consequences are shown before commit, how completion is acknowledged.
- **Each form factor the product ships on**: what changes on a narrow screen, with touch, with the on-screen keyboard, in the other theme.
- **Accessibility**: structure and headings, focus order and where focus goes when things open and close, names for unlabeled controls, what gets announced, contrast of the tokens used.
- **Components**: which existing ones are used unchanged, and which new ones are needed. A new reusable component is designed and added to the catalog first (`GOV-005`).

Use [references/screen-contract.md](references/screen-contract.md) as the shape, and drop sections that do not apply to this screen.

## The standard the contract has to meet

- **Real content throughout.** Real headings, labels, values and messages in the project's language; no `[Title]`, `TBD` or lorem ipsum (`GOV-002`). Placeholder content hides exactly the problems a contract exists to catch: the long name, the empty value, the label that does not fit.
- **As simple as the task allows** (`M2`). Do not add a wizard, a drawer or a confirmation the task does not need.
- **Conflicts resolved, not listed.** Where two rules pull apart, apply the trade-off order and write down the choice.
- **Deviations stated.** If the design departs from a rule on purpose, say so in the contract with the reason, and add it to `PROJECT.md` if it is a standing decision. An unexplained deviation will be filed as a defect by the next audit.

Before handing over, read the contract once as the person who will build it and once as the person who will audit it. Then list in it what must be looked at after implementation (sizes, themes, states, flows), so that "done" has a definition (`GOV-008`).

## Boundaries

Designing does not include building. Write the documents; implement only if the user asked for that as well. Do not move or rewrite design documents the project keeps outside the vault.
