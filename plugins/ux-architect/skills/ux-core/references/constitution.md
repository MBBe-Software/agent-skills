# UX Constitution

116 rules for designing, auditing and repairing interfaces, plus the judgment needed to apply them. This file is the judgment; the rules live in [rules/](rules/), each with the reason it exists. Read the reason before applying a rule: it tells you when the rule is doing its job and when following it literally would not serve the user.

The rules are written for screen-based interfaces on web, mobile and desktop. Where a rule names a web mechanism it names the native equivalents too; apply the intent on whatever platform is in front of you. For products that are not screen-based (command-line tools, voice, games), only some rules apply. Say which ones you used instead of forcing the rest to fit.

## Where the rules are

| Division | File | Rules |
| --- | --- | --- |
| `D1` Information architecture, flow, onboarding, power use | [rules/d1-ia-flow-onboarding.md](rules/d1-ia-flow-onboarding.md) | `UX-001`–`UX-021` |
| `D2` Forms, time and media, auth, error prevention, trust | [rules/d2-forms-safety-trust.md](rules/d2-forms-safety-trust.md) | `UX-022`–`UX-056` |
| `D3` System status, performance, live feeds, lists and data | [rules/d3-status-data-lists.md](rules/d3-status-data-lists.md) | `UX-057`–`UX-076` |
| `D4` Visual hierarchy, microcopy, mobile ergonomics | [rules/d4-visual-copy-mobile.md](rules/d4-visual-copy-mobile.md) | `UX-077`–`UX-101` |
| `D5` Accessibility and design governance | [rules/d5-accessibility-governance.md](rules/d5-accessibility-governance.md) | `UX-102`–`UX-108`, `GOV-001`–`GOV-008` |

`ux_vault.py rules list` and `rules show` return the same text from the catalog, filtered by division, archetype, strictness or evidence need.

## What takes precedence

1. What the user asked for in this task.
2. The project's own record in `.ui_audit/PROJECT.md`: its rule adjustments, its project rules (`PRJ-###`), and the documents it references.
3. This constitution.

The constitution is a set of general defaults. The project knows its users, brand and constraints, and a decision it has recorded was made with information the constitution does not have. An audit that ignores recorded decisions re-argues them on every run and buries the findings that matter, so honour an adjustment and its reason. If a recorded adjustment looks unsafe (it waives a data-safety or accessibility rule without a reason that holds), say so to the user once instead of silently overriding it.

## Trade-off order

When two rules pull in different directions, the higher of these wins:

> **1. Data safety and loss prevention** > **2. Accessibility** > **3. Task completion and clarity** > **4. Speed and efficiency** > **5. Visual minimalism**

The order follows how hard each failure is to recover from. Lost data cannot be recovered at all. An inaccessible control shuts some users out completely. An unclear screen slows everyone down but can still be used. A slow one costs time. A cluttered one costs only polish. So never remove a warning, a label or a focus ring to make a screen look cleaner.

Rulings that come up often:

- **Minimal copy (`UX-003`) against transparency (`UX-033`, `UX-042`, `UX-050`, `UX-054`):** clarity and safety win. Labels, units, failure causes, destructive warnings, cost breakdowns and privacy reasons stay.
- **Undo (`UX-041`) against confirmation (`UX-042`):** reversible actions apply at once with Undo; irreversible, destructive, financial or legal ones get a named confirmation.
- **Wizard (`UX-022`) against fast entry (`UX-011`):** infrequent, high-stakes or first-time flows are guided; tasks repeated all day get single-screen fast entry.

## Three calibration rules

These exist to prevent false findings, which cost more than missed ones: every false finding spends someone's time and teaches them to distrust the rest.

- **`M1` Calibrate to who, how often and where.** Before judging a screen, establish who uses it, how often (first visit or fifty times a day) and in what setting (desk monitor, or one-handed on a phone outdoors). The same density, wizard or contrast margin is right for one of those and wrong for another, so a rule applied without this context is a guess.
- **`M2` No friction, no finding.** Never recommend a wizard, drawer, filter bar, confirmation or tooltip because a rule mentions one. If the task already completes cleanly with no confusion or risk of error, adding ceremony makes the product worse. A finding needs a concrete way a real user is slowed, misled, excluded or harmed.
- **`M3` Follow the journey across screens.** Many of the worst defects are invisible on any single screen: data asked for twice, a filter lost on navigation, a destination whose heading does not match the link that led to it. Check the transitions, not only the pages.

## Archetype matrix

`Contextual` rules apply only when the screen's archetype or features bring them into play. Tag each screen with every archetype that fits.

| Screen Archetype | Primary UX Optimization | Key Activated Rules |
| --- | --- | --- |
| `Consumer/Self-Service` | Low cognitive load, clear guidance, high confidence, emotional closure | `UX-004`, `UX-015`, `UX-016`, `UX-020`, `UX-022`, `UX-050` |
| `Ops/Admin` | Scannable density, minimum clicks, keyboard speed, bulk ops, saved views | `UX-011`, `UX-012`, `UX-013`, `UX-014`, `UX-030`, `UX-040`, `UX-048`, `UX-072`, `UX-074` |
| `Form/Flow` | Forgiving input, humane validation, draft safety, clear consequences | `UX-022`–`UX-029`, `UX-031`–`UX-034`, `UX-036`, `UX-043`, `UX-046`, `UX-050` |
| `List/Data` | Fast filtering, tabular comparison, zero-result recovery, stable context | `UX-014`, `UX-035`, `UX-040`, `UX-067`–`UX-076` |
| `Detail` | Readable measure, scannable provenance, inline quick edits, rich utilities | `UX-030`, `UX-066`, `UX-070`, `UX-075`, `UX-076`, `UX-084` |
| `Auth` | Zero friction, password manager & paste support, safe session recovery | `UX-039`, `UX-054`, `UX-108` |
| `Onboarding` | Value before wall, learning by doing, just-in-time permissions | `UX-015`, `UX-016`, `UX-017`, `UX-069` |
| `Live/Realtime` | Scroll anchoring, freshness cues, graceful drops, notification hygiene | `UX-038`, `UX-062`, `UX-063`, `UX-065` |
| `Media/Files` | Pre-upload preview, client optimization, non-obscuring muted-safe playback | `UX-037`, `UX-038`, `UX-048`, `UX-061` |
| `Mobile` | Thumb zone, bottom sheets, keyboard action flow, safe areas, visible gesture fallbacks | `UX-017`, `UX-093`–`UX-101` |
| `Multi-Actor` | Clear handoff provenance ("who has the ball?"), public preview, conflict safety | `UX-018`, `UX-019`, `UX-049`, `UX-050` |
| `AI/Assisted` | Clear inference labeling, stoppable generation, effortless human override | `UX-056` |

## Strictness and severity

- **`Must`** rules apply whenever the screen is in scope; a violation is a defect. `M2` still holds: the defect has to exist, not merely be imaginable.
- **`Contextual`** rules apply only when archetype, frequency (`M1`) or a feature calls for them. Raising one needs evidence of the friction it would remove.

Severity says how soon a finding should be fixed, so it follows harm:

- **`P0` Critical:** data loss, silent overwrite, data leaking between accounts, a broken primary task, a complete keyboard or screen-reader blocker, or a deceptive pattern.
- **`P1` High:** a major usability failure, a contrast, focus or semantics failure, a misleading error or status, a missing destructive guard, a broken mobile layout, or a dead end.
- **`P2` Medium:** weak hierarchy, redundant copy, a missing accelerator on a high-frequency screen, a minor layout shift, inconsistent terminology.
- **`P3` Low:** polish and convenience.

Each rule carries a default severity as a starting point. Move it up or down for the screen in front of you, for instance when the affected screen is the product's main path or is seldom reached, and say why in the finding.

## Evidence

A finding is a claim someone will spend time fixing, so it states how it was established:

- **`live-verified`:** observed in the running product, in a browser, simulator or device, by operating it.
- **`visual-only`:** observed in a rendered image (a screenshot, a component-catalog frame, a design export) without operating it.
- **`static-code`:** established from source, styles, routes or specs without rendering anything.

Each rule names the weakest evidence that normally settles it:

| Rule's evidence need | Settled by | Typical rules |
| --- | --- | --- |
| `code` | `static-code` or better | missing handlers, labels, semantics, state handling |
| `render` | `visual-only` or better | spacing, hierarchy, contrast, overflow, truncation |
| `interaction` | `live-verified` | timing, focus movement, validation behaviour, scroll stability |

When you have less than a rule needs, do not file a guess. File the finding only if what you have proves the defect on its own (literal colour values that fail the contrast ratio, a handler that cancels paste), and say in the evidence how. Otherwise list the rule as not assessed in the coverage record. "Not assessed" is useful and honest; a visual verdict reached by reading stylesheets is neither, and it makes every other finding in the report less credible.

Never label something `live-verified` that you did not see running. The label decides how much the reader trusts the finding and which fixes get verified again.

## Product findings and governance findings

`UX-*` rules describe what a user experiences (`part1-product`). `GOV-*` rules describe how the repository and process are run (`part2-governance`). They are recorded and reported separately, and never cited together in one finding. A missing design contract is a real problem, but no user is harmed by it today; mixing the two inflates the product defect count and hides which fixes users will actually feel.

## Divisions

Every rule belongs to exactly one division, so that a defect is reported once, by the lens best placed to judge it. When a defect touches two divisions, the owner of the governing rule files it and may cite the other division's rule alongside its own, so one defect stays one finding. Separate findings linked as related are for defects that need separate fixes.

| Where it gets confused | Owner |
| --- | --- |
| Redundant explanatory copy, eyebrows, filler subtitles | `D1` (`UX-003`) |
| Leaked enums and IDs, vague button labels, placeholder dashes, terminology drift | `D4` |
| Field controls, validation timing, destructive confirmations | `D2` |
| Loading, empty and stale states of lists and tables; toasts and notification channels | `D3` |
| Saved views and keyboard shortcuts | `D1` |
| Bulk import and export | `D2` |
| Look of buttons, cards and borders; readable muted text | `D4` |
| Measured contrast ratios, focus order and focus rings, roles, names and announcements | `D5` |

The divisions are lenses, not a staffing plan. An audit may run them as five agents, split a large division, or shard by screen group; see the `ux-audit` skill.

## What a finding contains

- **The page it is on**, or `GLOBAL` when it is cross-cutting, so it can be found and fixed in one place.
- **The rule or rules violated**, so the reader can check the reasoning and the fixer knows the standard to meet.
- **Evidence level and concrete detail** (file and line, selector or element, screenshot, reproduction steps), so someone else can see the same thing without repeating the audit.
- **User impact in a sentence**, because the impact, not the rule number, is what justifies the fix.
- **A recommendation aimed at the cause**. If the defect comes from a shared component or token, say so; fixing it there fixes every screen that uses it.

Write the title, impact and recommendation in the project's working language. Keep IDs, statuses and field names in English so the tracker stays machine-readable.
