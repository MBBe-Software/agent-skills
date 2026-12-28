# Screen contract

A shape for `.ui_audit/05_Design/screens/<slug>.md`. Fill it with real content in the project's language and remove sections that do not apply. The rule IDs show which rules each part answers to; their reasons are in the constitution.

---

# <Screen name> — `<route or navigation ID>`

## Context
- **Job** (`UX-001`): the single thing this screen is for.
- **Users, frequency, setting** (`M1`): who, how often, on what device and in what situation.
- **Archetypes**: the ones that apply.
- **Arrival** (`UX-002`, `M3`): the label that leads here and the heading it lands on; what the user has already provided.
- **Navigable state** (`UX-010`): what survives Back, refresh, relaunch and a shared link (tab, filters, sort, selection).
- **Exit**: where a successful user goes next, and how others leave.

## First view (`UX-003`, `UX-006`, `UX-077`–`UX-086`)
- **Heading**: the actual text.
- **Primary content**: what is visible without scrolling at the smallest and largest supported sizes.
- **Primary action** (`UX-079`, `UX-088`): one, named for its outcome.
- **Other actions** (`UX-080`): labels and their weight (secondary, quiet, destructive).
- **Grouping**: how the content is organised, in terms of spacing and hierarchy.

## States (`GOV-007`)

| State | When | What the user sees (actual copy) |
| --- | --- | --- |
| Loading (`UX-058`) | | |
| First-use empty (`UX-069`) | | |
| No results (`UX-068`) | | |
| Error (`UX-045`, `UX-047`) | | |
| Stale or refreshing (`UX-062`) | | |
| Populated (`UX-087`, `UX-089`) | | |
| Offline (`UX-064`) | | |
| Restricted (`UX-051`) | | |

## Interaction and safety
- **Entry pattern** (`UX-011`, `UX-022`): fast single-screen entry or guided steps, and why.
- **Defaults and required fields** (`UX-025`, `UX-034`).
- **Validation and recovery** (`UX-028`, `UX-045`, `UX-046`).
- **Reversible actions** (`UX-041`): what applies immediately with Undo.
- **Irreversible actions** (`UX-042`, `UX-050`): the confirmation's wording and the consequence it shows.
- **Unsaved work** (`UX-024`, `UX-043`).
- **Completion** (`UX-020`): what confirms success and what the user can do next.
- Only where they apply: time and time zones (`UX-035`, `UX-036`); who is waiting on whom (`UX-018`); live updates (`UX-065`); uploads and media (`UX-037`, `UX-038`); generated content (`UX-056`).

## Form factors (`UX-093`–`UX-101`)
- **Narrow / touch**: what changes in layout and controls; what replaces tables, dialogs and hover.
- **On-screen keyboard** (`UX-096`): what stays visible and how the action key moves through the form.
- **Other themes, orientations and text sizes** (`UX-086`, `UX-098`).

## Accessibility (`UX-102`–`UX-108`)
- **Structure**: headings and regions.
- **Focus**: order, and where focus goes when overlays open and close and when items are removed.
- **Names and announcements**: names for controls without visible text; what is announced when status changes.
- **Contrast**: the tokens used for text, icons and boundaries, and their ratios.

## Components (`GOV-004`–`GOV-006`)
- **Reused unchanged**: existing components this screen uses.
- **New shared components**: name, layer, parameters and states; these go into the catalog before the screen is built.
- **Structure in code**: the screen shell and the feature modules that own data and states.

## Deviations
Rules this design departs from on purpose, with the reason.

## To check after implementation (`GOV-008`)
Sizes, themes, states and flows that must be looked at in the rendered product before this screen is called done.
