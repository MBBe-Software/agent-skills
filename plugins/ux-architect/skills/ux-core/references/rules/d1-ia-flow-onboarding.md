# D1 — IA, Flow, Onboarding & Power-User

Information architecture, screen focus, onboarding without forced tours, multi-actor provenance, peak-end closure, and power-user efficiency.

Each rule gives its strictness, the archetypes that activate it, its default severity and the weakest evidence that normally settles it, then the rule, why it exists and, where it helps, an example. [constitution.md](../constitution.md) explains how to apply them.

## 1A. Information Architecture, Focus & Cognitive Load

### UX-001 — Single Primary Job per Screen
`Must` · `All` · `P2` · evidence `code`

Every screen owns one clear primary job. When unrelated jobs compete, split them into separately addressable tabs, sub-routes or screens instead of stacking them in one long scroll.

**Why:** A screen with one job can be understood, linked to, tested and returned to. Stacked jobs make users hunt for theirs and make every later change riskier.

**Example:** *Wrong:* one page stacking profile settings, billing history, team permissions and API webhooks. *Right:* addressable sections such as `/settings/profile`, `/settings/billing`, `/settings/team`.

### UX-002 — 5-Second Orientation & Information Scent
`Must` · `All` · `P2` · evidence `render`

Within seconds of landing, a user can tell where they are, what they are looking at and the most likely next action. The destination's heading matches the label that led there (`M3`).

**Why:** People follow information scent: if the destination does not echo what they chose, they assume they went the wrong way and back out. Orientation is the precondition for every other task.

### UX-003 — Zero Eyebrow Text & Redundant Helper Copy (Elimination Test)
`Must` · `All` · `P2` · evidence `code`

Let layout, hierarchy and spacing explain structure. Remove eyebrow labels, duplicated titles and filler subheadings. Test every sentence: "if this text were removed, could a user misunderstand an action, value, status or serious consequence?" If not, delete it. Keep essential labels, units, failure causes, destructive warnings and accessible names.

**Why:** Every extra line competes with the content for attention and pushes it down the screen. Text that restates the obvious trains users to skip text, including the lines that matter.

**Example:** *Wrong:* eyebrow `ACCOUNT OVERVIEW` above heading `Account Overview` above subtitle `Manage your account settings and preferences below`. *Right:* heading `Account` directly above grouped controls.

### UX-004 — Progressive Disclosure
`Contextual` · `All` · `P2` · evidence `render`

Keep the initial view on the primary workflow most users need. Put advanced options, rarely used filters and technical metadata behind expandable controls.

**Why:** Showing everything at once makes the common case as hard as the rare one. Deferring rare options costs experts one step and saves everyone else the scan.

### UX-005 — Chunking & Choice Budget
`Must` · `All` · `P2` · evidence `code`

Avoid presenting more than about 5–7 ungrouped peer options in one menu, bar or card group. Organise larger sets into meaningful categories.

**Why:** Decision time grows with the number of options (Hick's law) and working memory holds only a few items. Grouping turns one long scan into a short scan plus a jump.

### UX-006 — Above-the-Fold Value Integrity
`Must` · `All` · `P2` · evidence `render`

Do not spend the initial viewport on oversized decorative banners or redundant hero blocks. The primary content or primary action is visible and meaningful without scrolling.

**Why:** Users decide from the first screenful whether they are in the right place, and a meaningful share never scroll. Decoration there hides the reason the screen exists.

### UX-007 — Transfer Complexity to the System (Tesler's Law)
`Must` · `All` · `P2` · evidence `code`

Whenever the system can safely compute, format, infer or match a value, it does so instead of asking the user.

**Why:** Complexity does not disappear; someone absorbs it. The system can absorb it once and correctly for everyone, whereas each user absorbs it slowly and with errors.

### UX-008 — Recognition over Recall
`Must` · `All` · `P2` · evidence `code`

Never make users remember an ID, price, code or earlier choice from a previous screen. Show the relevant context beside the decision that needs it.

**Why:** Recognising is far more reliable than recalling. Anything users must carry in their head between screens gets mistyped, or sends them back to look it up.

### UX-009 — No Dead Ends
`Must` · `All` · `P1` · evidence `code`

Empty screens, completion pages, permission blocks and error states always offer a relevant next action or a safe way back.

**Why:** A screen with no way forward strands the user at the moment they most need guidance. The only exits left are the back button and giving up.

### UX-010 — Context-Preserving Navigation, Deep Linking & Cross-Page Continuity
`Must` · `All` · `P1` · evidence `code`

Reflect active tabs, filters, sort order and detail selection in navigable state (the URL on the web; deep links and state restoration in native apps) so that Back, refresh, relaunch and shared links keep context. Never ask again for data entered on a previous screen.

**Why:** Users treat Back, refresh and shared links as safe. When those silently reset their work, they stop trusting navigation and start redoing or avoiding steps.

## 1B. Frequency of Use & Power-User Efficiency

### UX-011 — Frequency-Calibrated Density (Guided vs. Fast-Entry)
`Contextual` · `Ops/Admin, Form/Flow` · `P2` · evidence `code`

Use guided multi-step flows for infrequent or high-stakes tasks, and single-screen fast entry with scannable density (or a compact/comfortable toggle) for screens used repetitively all day.

**Why:** Guidance that reassures a first-time user is pure overhead on the sixtieth repetition. The cost of every extra step is multiplied by how often the task is done.

**Example:** *Wrong:* forcing an operator who logs 60 records a day through a 4-step wizard. *Right:* a single-screen quick-entry form with smart defaults, keyboard flow and instant save.

### UX-012 — Workflow Accelerators (Duplicate, Template, Save & Add Another)
`Contextual` · `Ops/Admin, Form/Flow` · `P2` · evidence `code`

For repetitive record creation, provide one-step duplicate/clone, starter templates, memory of recent selections and a "Save and add another" action.

**Why:** Repeated entry is mostly the same values again. Each value the system carries forward removes a keystroke and a chance of error from every repetition.

### UX-013 — Discoverable Keyboard Shortcuts & Quick Command Access
`Contextual` · `Ops/Admin, List/Data` · `P3` · evidence `code`

High-frequency workspaces support predictable, discoverable keyboard shortcuts (Enter to submit, Esc to dismiss, `/` to focus search, a command palette where justified) without overriding browser, OS or assistive-technology bindings.

**Why:** Expert speed comes from keeping hands on the keyboard. Shortcuts nobody can discover help nobody, and shortcuts that take over system or screen-reader keys break tools users depend on.

### UX-014 — Saved Views, Recents & Preference Persistence
`Contextual` · `Ops/Admin, List/Data` · `P2` · evidence `code`

Persist the user's chosen sort order, view mode, density, page size, pinned items and reusable saved filter views across visits.

**Why:** Rebuilding the same view on every visit is unpaid work. Preferences that persist make the product the user's own tool rather than a fresh start each time.

## 1C. First-Value Onboarding, Multi-Actor Provenance & Peak-End Closure

### UX-015 — No Mandatory Blocking Product Tours
`Must` · `Onboarding, Consumer/Self-Service` · `P2` · evidence `interaction`

Never lock new users into a forced multi-step tooltip tour. Teach through self-evident UI, single in-context hints at the moment of action, starter templates or sample data, or a skippable checklist with "Don't show again".

**Why:** People learn by doing their own task, not by reading about controls they have not needed yet. A forced tour delays first value and is forgotten before it becomes useful.

**Example:** *Wrong:* a dimmed screen with six sequential popovers before the user can click anything. *Right:* a clean workspace with one dismissible setup checklist or a pre-populated example item.

### UX-016 — Value Before Wall (Progressive Profiling)
`Contextual` · `Onboarding, Consumer/Self-Service` · `P2` · evidence `code`

Show the product's value before demanding heavy account setup or exhaustive profile fields. Collect secondary attributes progressively, when they become relevant.

**Why:** Before users have seen any value, every required field is a reason to leave. Asking later, in context, gets better answers from people who now have a reason to give them.

### UX-017 — Just-in-Time Permission Priming
`Must` · `Onboarding, Mobile` · `P1` · evidence `code`

Never trigger OS permission prompts (camera, location, microphone, notifications) at launch. Request each one when the user invokes the feature that needs it, after a plain-language explanation of why.

**Why:** A prompt without context gets denied, and on most platforms a denial is hard to reverse. Asking at the moment of need makes the reason obvious and the grant likely.

**Example:** *Wrong:* location, push and camera prompts fired on first launch, before the home screen. *Right:* asking for location only when the user taps `Find nearby stores`, after one line explaining why.

### UX-018 — Multi-Actor Process Provenance ("Who Has the Ball?")
`Contextual` · `Multi-Actor` · `P1` · evidence `code`

In approval, review, matching or counterparty flows, never show a bare "Pending". Show whose action is awaited, the next step, the expected time or condition, and what the user can do now (remind, edit, withdraw, cancel).

**Why:** "Pending" tells users the system knows something they do not. Without knowing who must act and by when, they cannot decide whether to wait, chase or give up, so they contact support.

**Example:** *Wrong:* a status chip reading `Pending`. *Right:* `Waiting for the owner's approval — usually within 2 hours · [Cancel request]`.

### UX-019 — Recipient / Public-View Preview
`Contextual` · `Multi-Actor, Form/Flow` · `P2` · evidence `code`

When users author profiles, listings, invitations or anything else other people will see, offer a clear preview of how it will appear to them.

**Why:** Authors cannot see their own work from the outside. Without a preview they find mistakes only after the audience has.

### UX-020 — Meaningful Completion Closure (Peak-End Rule)
`Must` · `Form/Flow, Consumer/Self-Service` · `P2` · evidence `interaction`

Do not dismiss important completions (payments, bookings, applications, published reports) with a brief toast. Present a confirmation summary, a copyable reference and clear next actions.

**Why:** People judge an experience largely by its peak and its end. After a high-stakes action they need proof it worked and something to refer back to; a vanishing toast leaves doubt, and doubt produces duplicate submissions and support requests.

**Example:** *Wrong:* closing a payment screen with a 2-second `Success` toast and returning to an empty list. *Right:* a confirmation summary with the details, a copyable `#REF-4821`, a receipt link and `Add to calendar`.

### UX-021 — Zero Mid-Task Interruption Hygiene
`Must` · `All` · `P1` · evidence `interaction`

Never interrupt an active form, checkout or editing task with rating prompts, promotions, surveys or unrelated system modals.

**Why:** An interruption mid-task costs the user their train of thought and sometimes their input, in exchange for something that could have waited for a natural pause.
