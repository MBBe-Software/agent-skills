# D3 — System Status, Performance, Live Feeds & Data/Lists

Responsiveness, loading choreography, optimistic UI, CLS, offline resilience, live-feed stability, micro-utilities, search, filters, tables, and metrics.

Each rule gives its strictness, the archetypes that activate it, its default severity and the weakest evidence that normally settles it, then the rule, why it exists and, where it helps, an example. [constitution.md](../constitution.md) explains how to apply them.

## 3A. System Status, Perceived Performance & Live Feeds

### UX-057 — Immediate Feedback & Doherty Threshold
`Must` · `All` · `P2` · evidence `interaction`

Acknowledge every interaction visually (pressed, active or pending) within about 100 ms, and never leave an operation longer than about 400 ms without feedback.

**Why:** Under roughly 100 ms a response feels caused by the user's own action. After a few hundred milliseconds of silence people assume the tap missed and repeat it, which causes double actions.

### UX-058 — Duration-Calibrated Loading Feedback
`Must` · `All` · `P2` · evidence `interaction`

Match loading feedback to duration: nothing for waits under about 300 ms (to avoid flicker), layout-matched **skeletons** from about 300 ms to 3 s, and beyond that real progress, a stage description and a way to cancel or continue in the background.

**Why:** A spinner that flashes is noise, a skeleton tells users what is coming and where, and for long waits only real progress lets them decide whether to stay.

### UX-059 — Optimistic UI Discipline
`Contextual` · `All` · `P1` · evidence `code`

Use optimistic updates with clean rollback for low-risk actions (likes, bookmarks, ordering). Never show success before server confirmation for financial, legal, permission or irreversible changes.

**Why:** Optimism makes cheap actions feel instant, and a rare rollback is tolerable there. Telling someone a payment or permission change succeeded when it did not is misinformation they will act on.

### UX-060 — Zero Layout Shift (CLS Stability)
`Must` · `All` · `P2` · evidence `render`

Reserve space for images, dynamic cards, banners and late-loading fonts so arriving content never moves controls under the user's pointer or thumb.

**Why:** Layout that shifts while loading causes taps on the wrong control — sometimes a destructive one — and makes reading feel unstable.

### UX-061 — Background Task Continuity & Global Status
`Contextual` · `Ops/Admin, Media/Files` · `P2` · evidence `interaction`

Long-running jobs the user starts keep running when they navigate away, with progress and completion shown in a calm global status indicator.

**Why:** Tying a long job to one screen either holds the user hostage or loses the job. They should be free to keep working and still learn when it finishes.

### UX-062 — Freshness & Cache Transparency (`stale` / `refreshing`)
`Contextual` · `List/Data, Live/Realtime` · `P2` · evidence `interaction`

When refreshing cached data in the background, keep the existing data visible rather than blanking the screen, and show when it was last updated and that a refresh is in progress.

**Why:** Blanking valid content to reload it discards something useful and makes the app feel slower than it is. Showing freshness lets users judge how far to trust what they see.

### UX-063 — Notification Hierarchy & Anti-Fatigue Hygiene
`Must` · `All` · `P2` · evidence `interaction`

Match the channel to the urgency: field errors *inline*, scope-wide warnings in a *banner*, brief confirmations in an *auto-dismissing toast* (kept longer when it carries Undo), blocking decisions in a *modal*. Prevent toast pile-ups, group repetitive low-priority notices, and give users control over notification channels and frequency.

**Why:** When everything interrupts, nothing stands out and users learn to dismiss all of it. Reserving the loud channels for what is urgent keeps them meaningful.

### UX-064 — Offline & Reconnection Grace
`Must` · `All` · `P1` · evidence `interaction`

Detect offline states without collapsing into an error wall: keep already-loaded content readable, mark the offline status clearly, and sync queued changes safely on reconnection.

**Why:** Connectivity drops are routine, especially on mobile. Treating them as fatal throws away content the user already had and work they had already done.

### UX-065 — Live-Feed Scroll Stability (No Reading/Click Jump)
`Contextual` · `Live/Realtime` · `P1` · evidence `interaction`

When live updates arrive in streams, scoreboards, logs or tables, never move the viewport under a user who is reading or about to click. Anchor the scroll position or show an unobtrusive `3 new updates — Show` control.

**Why:** Content that jumps makes users lose their place and activate the wrong row, with real consequences when the row carries an action.

**Example:** *Wrong:* prepending live events every 3 seconds, moving the row the user is about to click. *Right:* pausing auto-prepend while the user is scrolled down and showing a `4 new events — View` button.

### UX-066 — Frictionless Micro-Utilities (Copy, Native Actions, Link Metadata)
`Must` · `All` · `P3` · evidence `code`

Provide one-step copy with immediate confirmation for codes, IBANs, invite links and reference IDs; connect phone numbers and addresses to the platform's dialler and maps; and make shared links produce a meaningful title and summary preview.

**Why:** These are small tasks done constantly. Manual selection and retyping is slow and error-prone, particularly on touch screens, and the platform already does it better.

## 3B. Data Visualization, Lists, Search & Discovery

### UX-067 — Visible Active Filters & One-Click Clear
`Must` · `List/Data` · `P2` · evidence `code`

Show every active filter and search term as a removable chip, with a `Clear all filters` action always within reach.

**Why:** A filter the user cannot see makes the list look wrong or incomplete, and they lose trust in the data instead of noticing the filter.

### UX-068 — Zero-Result Search Recovery
`Must` · `List/Data` · `P2` · evidence `code`

Never stop at "No results found". Say which active filter or term narrowed the set, suggest relaxing or correcting the query, and offer a one-step reset.

**Why:** An empty result is a dead end unless the user can see why it is empty. Often the cause is a forgotten filter, not missing data.

**Example:** *Wrong:* an empty table showing only `No results found.` while three hidden filters stay active. *Right:* `No matches for 'Atlas' with Status: Archived · [Remove 'Archived' filter] [Clear all filters]`.

### UX-069 — Actionable Onboarding Empty State
`Must` · `List/Data, Onboarding` · `P2` · evidence `code`

First-use empty views state the area's purpose in a line and offer one unmistakable primary action to create the first record — never a blank grid.

**Why:** An empty screen is the user's first impression of a feature. Blank, it looks broken or pointless; with a purpose and an action it becomes the starting point.

### UX-070 — Distinguish Missing/Unavailable Data from True Zero
`Must` · `List/Data, Detail` · `P1` · evidence `code`

Never render null, unmeasured or unavailable values as `0` or as success. Distinguish a true zero from missing data both visually and in words.

**Why:** `0` is a fact and "unknown" is not. Showing one for the other leads to wrong conclusions about revenue, stock or health.

### UX-071 — Scannable Tables, Tabular Numerals & Sticky Headers
`Must` · `List/Data` · `P2` · evidence `render`

Left-align text columns, right-align numeric and currency columns with tabular (fixed-width) numerals, and keep column headers visible while scrolling long tables.

**Why:** Right-aligned fixed-width digits line up by magnitude, so numbers can be compared at a glance. A header that scrolls away turns columns into unlabelled data.

### UX-072 — Contextual Bulk-Action Bar on Selection
`Contextual` · `List/Data, Ops/Admin` · `P2` · evidence `code`

Keep bulk actions out of permanent header chrome. Reveal a contextual bulk-action bar with the selection count once one or more items are selected.

**Why:** Bulk actions that are always visible but usually disabled add clutter. Shown on selection, they appear when relevant and confirm how many items will be affected.

### UX-073 — Pagination vs. Infinite Scroll Discipline
`Contextual` · `List/Data` · `P2` · evidence `code`

Use pagination or an explicit *"Load more"* for management, comparison, lookup and return-to-item lists. Reserve infinite scroll for passive discovery feeds, without making the footer unreachable or losing scroll position on return.

**Why:** Infinite scroll gives items no stable position, so users cannot return to one, judge how much remains or reach the footer. Those are exactly the needs of working lists.

### UX-074 — Context-Preserving Quick Peek (Drawer / Split View)
`Contextual` · `List/Data, Ops/Admin` · `P2` · evidence `code`

When users inspect items one after another from a filtered list, provide a side panel or split view so they keep their scroll position and filter context.

**Why:** Full navigation for each item costs a round trip and the user's place in the list. Reviewing ten items should not mean rebuilding the view ten times.

### UX-075 — Contextualized & Comparative Metrics
`Must` · `List/Data, Detail` · `P2` · evidence `code`

Never show a bare number. Give its unit or explicit currency symbol/ISO code, its scope (item or aggregate), its time frame and, where helpful, a comparison baseline such as the prior period or a target.

**Why:** A number without unit, scope and period cannot be interpreted, and different people will interpret it differently. A baseline turns a value into information.

### UX-076 — Full-Target Row/Card Hit Area & No Critical Data Truncation
`Must` · `List/Data, Detail` · `P2` · evidence `render`

Never silently truncate decision-critical fields (dates, prices, full statuses, distinguishing names). When a card or row looks interactive as a unit, make its whole surface activate it, apart from discrete nested action buttons.

**Why:** Truncation hides exactly the detail that distinguishes one item from the next, and a target smaller than it looks causes missed taps and the impression that the UI is unresponsive.

**Example:** *Wrong:* a price truncated to `$1,24...` and only a tiny chevron clickable on a card that highlights as a whole. *Right:* the full `$1,240.00 USD` and the entire card opening the detail view.
