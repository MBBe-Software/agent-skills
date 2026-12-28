# D5 — Accessibility (WCAG 2.2 AA+) & Design Governance

WCAG 2.2 AA+ accessibility (Part I) and design/engineering governance contracts, atomic layering, state catalogs, and visual verification (Part II, reported separately).

Each rule gives its strictness, the archetypes that activate it, its default severity and the weakest evidence that normally settles it, then the rule, why it exists and, where it helps, an example. [constitution.md](../constitution.md) explains how to apply them.

## 5A. Accessibility & Inclusive Design (WCAG 2.2 AA+)

### UX-102 — Full Keyboard Operability & Logical Focus Order
`Must` · `All` · `P0` · evidence `interaction`

Every interactive control works by keyboard alone (Tab, Shift+Tab, Enter, Space, Esc, arrow keys) — and on touch platforms through the screen reader's focus navigation and switch control — in an order that matches the visual reading order, with no focus traps.

**Why:** Many people cannot use a pointer, because of motor or visual disability, injury or preference. If a control cannot be reached without one, the feature behind it does not exist for them (WCAG 2.1.1, 2.1.2, 2.4.3).

### UX-103 — Focus Management & Predictable Focus Return
`Must` · `All` · `P1` · evidence `interaction`

Opening a modal, drawer or popover moves focus into it and keeps it there. Closing it, or deleting the focused item, returns focus to the invoking control or a logical neighbour.

**Why:** Keyboard and screen-reader users are wherever focus is. If focus stays behind an overlay or resets to the top of the page, they are lost and must navigate from the start again.

### UX-104 — Visible High-Contrast Focus Indicator
`Must` · `All` · `P1` · evidence `code`

Never suppress the focus indicator (for example `outline: none`) without replacing it with a clear, high-contrast one on every interactive control.

**Why:** The focus indicator is the keyboard user's cursor. Without it they cannot tell what the next key press will act on.

### UX-105 — Semantic Structure & Proper Control Selection
`Must` · `All` · `P1` · evidence `code`

Use the platform's native semantic elements and roles: links for navigation, buttons for actions, a sequential heading hierarchy and landmark regions; in native UI, the correct accessibility roles and traits. Never imitate a control with a generic clickable container.

**Why:** Assistive technology builds its model of the screen from semantics, not appearance. A clickable container looks like a button but is announced as nothing, and it cannot be focused or activated from the keyboard.

**Example:** On the web — *Wrong:* `<div onClick={save}>Save</div>` with no role or keyboard activation, and a jump from `<h1>` to `<h4>`. *Right:* `<button type="button" onClick={save}>Save schedule</button>` inside `<main>` with `<h1>` then `<h2>`.

### UX-106 — Accessible Names & Assistive Technology Live Announcements
`Must` · `All` · `P1` · evidence `code`

Give every control — especially icon-only buttons and inputs — a clear accessible name, and announce dynamic status changes, errors and async completions to assistive technology (web `aria-live`, `role="status"`, `role="alert"`; native accessibility announcements and live regions).

**Why:** An unnamed control is announced as just "button", and a visual change that is not announced never happened for someone who cannot see the screen.

### UX-107 — Color Contrast & 200% Text Reflow
`Must` · `All` · `P1` · evidence `render`

Meet at least 4.5:1 contrast for normal text and 3:1 for large text, icons and control boundaries, and keep all content and functionality available at 200% text scaling.

**Why:** Low contrast makes text unreadable for people with low vision and for anyone in bright light. Many people depend on enlarged text, and a layout that clips or hides content at larger sizes locks them out (WCAG 1.4.3, 1.4.4, 1.4.11).

### UX-108 — Session Timeout Warnings, Extensions & State Preservation
`Contextual` · `Auth, Form/Flow` · `P1` · evidence `interaction`

Warn users before a session or timed step expires, let them extend it easily, and preserve in-progress input and location across re-authentication.

**Why:** People get interrupted, read slowly or use assistive technology that makes everything take longer. A silent timeout destroys their work for being slow (WCAG 2.2.1).

## 5B. Design & Engineering Governance

Governance findings describe the repository and its process, not what a user sees. Record them as `part2-governance` so they never inflate the product defect count.

### GOV-001 — Pre-Code Design Contract (`DESIGN.md`)
`Must` · `Governance` · `P2` · evidence `code`

Before building major screens or flows, document visual direction, semantic tokens and per-screen composition contracts (above-the-fold structure, primary content, interaction behaviour, reuse boundaries) in the project's design contract. By default that is `.ui_audit/05_Design/DESIGN.md`; a project that keeps it elsewhere declares the location in `.ui_audit/PROJECT.md`.

**Why:** Decisions made in code are made by whoever happens to write that code, are invisible to review and get made differently on the next screen. A written contract is what an implementation, and an audit, can be checked against.

### GOV-002 — Zero Unresolved Placeholders
`Must` · `Governance` · `P2` · evidence `code`

Never leave `[Title]`, `[Sample Text]`, `TBD` or `Lorem ipsum` in design specs, component stories or UI drafts. Decide and write realistic domain content up front.

**Why:** A placeholder is an unmade decision that passes review unnoticed. Real content exposes layout and wording problems — long names, empty values, awkward labels — while they are still cheap to fix.

**Example:** *Wrong:* a card spec reading `[Header Text] — [Metric Value] — Lorem ipsum`. *Right:* `Tonight's orders — 14 confirmed · 2 awaiting payment`.

### GOV-003 — Sequential, Contract-Faithful Implementation
`Must` · `Governance` · `P2` · evidence `code`

Implement planned screens in the order the contract sets, re-read the relevant contract section before each block, and record justified deviations back into the contract.

**Why:** A contract that implementation drifts away from stops describing the product, and then neither people nor agents can rely on it. Recording deviations keeps it true.

### GOV-004 — Single Component Catalog & Atomic Layering (`COMPONENTS.md`)
`Must` · `Governance` · `P2` · evidence `code`

Document reusable UI components in one catalog with an explicit layered hierarchy (`atoms` → `molecules` → `organisms` → `templates` → `pages`, or the equivalent the project declares), keeping base presentation components pure, single-purpose, typed and independent of feature or business state. By default the catalog is `.ui_audit/05_Design/COMPONENTS.md`; a project that keeps it elsewhere declares the location in `.ui_audit/PROJECT.md`.

**Why:** Without one catalog the same control gets rebuilt with small differences on every screen, and those differences are the inconsistencies users notice. Pure base components are the only ones that can be reused safely.

### GOV-005 — Design System First, Screen Usage Second
`Must` · `Governance` · `P2` · evidence `code`

When a reusable pattern is missing, add it to the shared design system with documentation and state examples first, then use it in screens. Never copy a one-off local variant.

**Why:** A local copy fixes one screen today and creates a second implementation to maintain forever. Fixes and accessibility improvements made to the shared component never reach it.

### GOV-006 — Thin Screen Shell & Encapsulated Feature Modules
`Must` · `Governance` · `P2` · evidence `code`

Keep route or screen entry points as thin layout shells composing encapsulated feature modules. Each module owns its data access, presentation and `loading`/`empty`/`error` states, without deep imports across features.

**Why:** When a screen file owns everything, states get forgotten and changes ripple unpredictably. A module that owns its states can be rendered, tested and audited in isolation.

### GOV-007 — Complete Visual State Catalog
`Must` · `Governance` · `P2` · evidence `code`

Register and render every meaningful module state (`loading`, `empty`, `error`, `partial`, `populated`, roles, tabs, dialogs) in an isolated component catalog such as Storybook, Widgetbook, SwiftUI Previews or Compose Previews.

**Why:** States that cannot be rendered on demand are never looked at, so they ship broken. A state catalog is also what makes visual review and screenshot-based auditing possible without reproducing each condition by hand.

### GOV-008 — Multi-Viewport & Real Visual Evidence Before Done
`Must` · `Governance` · `P1` · evidence `code`

Never mark UI work complete on a successful build or unit tests alone. Inspect every touched screen and state visually at the narrow and wide sizes the product supports, in each supported theme, and through the real interaction.

**Why:** A build proves the code compiles, not that the screen is usable. Most UI defects — overflow, overlap, contrast, a covered button — are visible only when rendered.
