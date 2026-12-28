# D2 — Forms, Temporal/Media, Auth & Error/Trust

Form ergonomics, date/time/timezone, file/media uploads, auth friction, error prevention, consequence previews, permissions, privacy, and AI transparency.

Each rule gives its strictness, the archetypes that activate it, its default severity and the weakest evidence that normally settles it, then the rule, why it exists and, where it helps, an example. [constitution.md](../constitution.md) explains how to apply them.

## 2A. Forms & Data Entry Ergonomics

### UX-022 — Wizard / Phased Grouping for Complex Infrequent Flows
`Contextual` · `Form/Flow, Consumer/Self-Service` · `P2` · evidence `code`

When an infrequent or high-stakes entry exceeds roughly 6–7 fields or spans distinct topics, split it into steps that each cover one mental task. For high-frequency operational entry, `UX-011` takes precedence.

**Why:** A long undivided form looks like more work than it is and mixes unrelated decisions. Steps let users finish one thought at a time and see progress.

### UX-023 — Step Progress, Effort Visibility & Free Navigation
`Contextual` · `Form/Flow` · `P2` · evidence `interaction`

Multi-step flows show the total, current and completed steps. Users can go back without losing data and review a consolidated summary before final submission.

**Why:** Not knowing how much is left is a leading reason people abandon flows, and losing data on going back punishes them for checking their own work.

### UX-024 — Automatic Draft Persistence & Resume
`Contextual` · `Form/Flow` · `P1` · evidence `code`

Long forms, rich editors and multi-step flows save drafts automatically, so a refresh, accidental navigation or dropped connection never erases the user's effort.

**Why:** Lost input is the most expensive failure a form can have: the user pays twice and trusts the product less the second time. This is why data safety heads the trade-off order.

### UX-025 — Smart Defaults (Never Pre-Check Legal/Financial Consent)
`Contextual` · `Form/Flow` · `P1` · evidence `code`

Pre-fill safe, high-probability defaults (currency, locale, recent workspace, a sensible date). Never pre-check legal terms, marketing opt-ins or paid add-ons.

**Why:** A good default saves most users a decision. A pre-checked consent or charge is a decision made for them: deceptive, and in many jurisdictions not valid consent at all.

### UX-026 — Conditional Branching (Hide Irrelevant Fields)
`Must` · `Form/Flow` · `P2` · evidence `code`

Hide fields made irrelevant by earlier answers rather than leaving them disabled, and reveal newly relevant fields in context.

**Why:** A disabled field still has to be read and wondered about. Removing what does not apply shortens the form to the user's actual case.

### UX-027 — Input-Appropriate Controls & Mobile Keyboard Matching
`Must` · `Form/Flow` · `P2` · evidence `code`

Match every field to its data type (email, phone, numeric, decimal, URL, date and range pickers) so the right keyboard and control appear, and accept harmless formatting such as spaces, dashes and currency symbols instead of rejecting valid input.

**Why:** The right keyboard removes mode switches on touch devices. Normalising input is trivial for software but an error message for the user.

### UX-028 — Humane Validation Timing (Reward Early, Punish Late)
`Must` · `Form/Flow` · `P2` · evidence `interaction`

Do not show validation errors while the user is still typing a field for the first time. Validate on blur or submit, and clear the error the moment the value is fixed.

**Why:** An error shown mid-typing blames the user for not having finished. Late validation corrects without scolding, and instant clearing rewards the fix.

**Example:** *Wrong:* the email input turns red with `Invalid email` after the user types `a`. *Right:* validation on blur or submit, with the error cleared as soon as the address is complete.

### UX-029 — Natural Single Input & Paste-Friendly Parsing
`Must` · `Form/Flow` · `P2` · evidence `interaction`

Prefer one natural input (full name, phone, address) over fragmented boxes. Where segmented inputs are used (for example a 6-digit code), pasting the full value fills every box.

**Why:** Fragments force users to split data the way the database stores it, and they break paste, autofill and password managers — the tools that make entry fast and accurate.

### UX-030 — Inline Editing to Preserve Context
`Contextual` · `Ops/Admin, Detail` · `P2` · evidence `code`

Simple single-field edits (title, status, quantity, note) happen in place rather than through a separate page or heavy modal.

**Why:** Navigating away to change one value costs the user their place and context, and the round trip dwarfs the edit.

### UX-031 — Single-Column Scanning Flow
`Must` · `Form/Flow` · `P2` · evidence `render`

Lay forms out in a single vertical column. Place side by side only short, tightly coupled pairs (start/end time, card expiry month/year, city/district).

**Why:** One column gives one unambiguous reading path. In multi-column forms people skip fields and misread which label belongs to which input.

### UX-032 — Selection Control Calibration
`Must` · `Form/Flow` · `P2` · evidence `code`

Show 2–5 choices directly as radio buttons, segmented controls or selection cards rather than hiding them in a dropdown. Give 10 or more choices a searchable picker.

**Why:** A dropdown hides the options and costs extra steps to see them. Visible options can be compared at a glance, and long lists are only usable with search.

### UX-033 — Proactive Constraint Guidance & Live Fulfillment
`Must` · `Form/Flow` · `P2` · evidence `interaction`

Surface rules such as password criteria, character limits and allowed file formats before the user fails, and update which are satisfied as they type.

**Why:** A rule revealed only by an error turns entry into guesswork. Stating it up front lets users get it right the first time.

### UX-034 — Mark the Minority (Required vs. Optional Clarity)
`Must` · `Form/Flow` · `P3` · evidence `code`

When most fields are required, label only the optional minority "(Optional)" instead of marking every required field. When most are optional, mark the required ones explicitly.

**Why:** Marking the majority adds noise without information. Marking the exception tells users exactly what they may skip or must not.

**Example:** *Wrong:* 8 fields where 7 carry a red `*` and the one optional field is unlabelled. *Right:* clean labels on the 7 required fields and `Notes (Optional)` on the other.

## 2B. Temporal, Media, File & Auth UX

### UX-035 — Temporal Clarity (Relative + Absolute Time & Timezone)
`Contextual` · `Form/Flow, List/Data, Detail, Live/Realtime` · `P2` · evidence `code`

Where recency matters, pair a relative label ("2h ago") with an accessible exact timestamp. On financial, legal, booking and audit records always show the absolute date and time with an explicit time zone.

**Why:** Relative times go stale and cannot be cited, and a bare clock time means different moments to people in different zones. Where money, law or scheduling is involved, that ambiguity becomes a dispute.

**Example:** *Wrong:* an invoice row showing only `2 days ago`, or `14:00` with no zone on a cross-region schedule. *Right:* `2h ago` with the full timestamp `24 Nov 2026, 14:30 UTC+3` available on audit and booking records.

### UX-036 — Calendar & Date-Range Ergonomics
`Contextual` · `Form/Flow, List/Data` · `P2` · evidence `interaction`

Offer contextual presets (Today, Tomorrow, This weekend, Last 7 days), allow typing for distant dates such as birth dates, move the end time sensibly when the start changes, and prevent invalid ranges (end before start).

**Why:** Most date choices are a handful of common ones, and paging a calendar back decades is absurd. Preventing an impossible range is cheaper than reporting it.

### UX-037 — Forgiving File & Image Upload UX
`Contextual` · `Media/Files` · `P2` · evidence `interaction`

Show size and format limits before selection; support drag-and-drop, the file picker and clipboard paste; show a preview with crop/rotate and per-file cancel; and where feasible compress or resize oversized images on the device instead of rejecting them.

**Why:** Uploads fail late and expensively, after the user has chosen, waited and been refused. Stating limits first and fixing what software can fix removes most of those failures.

### UX-038 — Media, Live Stream & Fallback Ergonomics
`Contextual` · `Media/Files, Live/Realtime` · `P2` · evidence `interaction`

Never autoplay audio unmuted. Remember volume, speed and quality preferences, keep controls from covering the focal content, show a graceful fallback for broken images, and during live-stream drops keep the last meaningful frame with reconnection status.

**Why:** Unexpected sound startles and embarrasses, and a blank or broken media area reads as a broken product. Keeping the last good state shows the system is recovering.

### UX-039 — Frictionless Authentication & Session Return
`Must` · `Auth` · `P1` · evidence `code`

Never disable paste in password, one-time-code, IBAN or other code fields. Provide the platform's autofill hints for password managers (web `autocomplete`, iOS `textContentType`, Android `autofillHints`), offer a show/hide password toggle, and return users to exactly where they were after signing in.

**Why:** Blocking paste and autofill pushes people toward weak, reused passwords and typing errors, so it lowers security while adding friction. Losing their place after login makes them redo navigation they had just done.

**Example:** *Wrong:* a paste handler that cancels the event on password or code fields, and dropping the user on the home screen after a session timeout. *Right:* paste and autofill work, the one-time code is offered by the keyboard, and the original destination is restored.

### UX-040 — Safe Bulk Import & Filter-Faithful Export
`Contextual` · `List/Data, Ops/Admin` · `P2` · evidence `interaction`

Bulk imports (CSV, spreadsheets) provide column mapping, a preview before commit and a row-level validation report. Exports honour the active filters and scope, and say so.

**Why:** A bulk operation multiplies any mistake by the number of rows. Preview and row-level errors let users fix the file instead of the database, and an export that silently ignores filters produces a confidently wrong report.

## 2C. Error Prevention, Safety Net & Consequence Transparency

### UX-041 — Undo Over Confirmation for Reversible Actions
`Must` · `All` · `P2` · evidence `interaction`

Apply reversible actions (archive, remove from a list, reorder, mute) immediately and offer a prominent Undo, rather than asking "Are you sure?".

**Why:** Confirmations on routine actions get dismissed by reflex, so they stop protecting anything, including the dangerous actions. Undo covers the mistake without taxing every correct action.

**Example:** *Wrong:* a blocking modal `Are you sure you want to archive this item?` on a reversible archive. *Right:* archiving at once with a persistent `Archived · [Undo]` toast.

### UX-042 — Named Confirmation & Calibrated Friction for Destructive Actions
`Must` · `All` · `P1` · evidence `code`

Permanent deletion and irreversible financial or legal actions require a confirmation whose button names the concrete act ("Delete account permanently", not "OK"). Actions with a large blast radius require additional explicit verification, such as typing a name.

**Why:** Where there is no undo, the confirmation is the only safety net, so it has to make the user actually read what will happen. Naming the act and its scope defeats reflexive clicking.

**Example:** *Wrong:* a modal asking `Are you sure?` with `[Cancel]` `[Yes]`. *Right:* `Delete project 'Atlas'? All 42 records will be permanently removed.` with `[Keep project]` `[Delete project permanently]`.

### UX-043 — Unsaved Changes Protection
`Must` · `Form/Flow` · `P1` · evidence `interaction`

Guard unsaved changes against accidental navigation or close with clear choices: save, discard and leave, or keep editing.

**Why:** Losing edits to a stray click or swipe is silent data loss. One prompt at that moment is far cheaper than redoing the work.

### UX-044 — Double-Submit & Race-Condition Protection
`Must` · `All` · `P1` · evidence `code`

Put the invoked control into a pending or locked state immediately so a second activation cannot submit twice, and cancel or ignore stale async responses when the user changes selection or scope.

**Why:** Double submissions create duplicate orders, payments and records that are costly to unwind. Late responses overwrite newer state and show data for something the user no longer has selected.

### UX-045 — Blame-Free, Solution-Oriented Error Messages
`Must` · `All` · `P1` · evidence `code`

Never stop at a raw code or blame the user. An error message calmly answers three things: what happened, why, and what the user can do now.

**Why:** An error is the moment the user most needs help. A message without a cause or a next step turns a recoverable problem into an abandoned task or a support ticket.

### UX-046 — Auto-Focus First Error & Clickable Error Summary
`Must` · `Form/Flow` · `P2` · evidence `interaction`

When validation fails in a long form, scroll to and focus the first invalid field, and when there are several errors provide a compact, clickable summary at the top.

**Why:** A failed submit with the error off-screen looks like nothing happened. Taking the user to the problem removes the search, and it is the only way keyboard and screen-reader users find it.

### UX-047 — Isolated Error Boundaries (Graceful Degradation)
`Must` · `All` · `P1` · evidence `code`

A failure in one widget, chart or secondary request must not take down the whole screen. Healthy sections keep working and the failed region gets its own retry.

**Why:** Users came for the whole screen, not the part that failed. Isolating the failure keeps most of the value available and makes the problem look as small as it is.

### UX-048 — Partial Success & Selective Retry Resilience
`Contextual` · `Ops/Admin, Media/Files` · `P1` · evidence `interaction`

In multi-item operations (bulk updates, multi-file uploads), report each item's outcome, keep the successes when one item fails, and allow retrying only the failures.

**Why:** All-or-nothing handling makes users redo work that already succeeded and hides which item was the problem.

### UX-049 — Concurrency & Conflict Resolution
`Contextual` · `Ops/Admin, Multi-Actor` · `P0` · evidence `interaction`

Never silently overwrite changes saved concurrently by another user or tab. Surface the conflict or difference and let the user resolve it.

**Why:** Last-write-wins is data loss that nobody is told about. The person whose work vanished finds out later, without knowing why.

### UX-050 — Consequence & Diff Preview (No Surprise Cost or Blast Radius)
`Must` · `Form/Flow, Multi-Actor, Consumer/Self-Service` · `P1` · evidence `code`

Before the user commits changes to pricing, schedules, access rules or notifications, show the concrete downstream effect: who will be notified, what will change, and the full itemised cost before final confirmation.

**Why:** Costs and side effects discovered afterwards are the fastest way to lose trust, and a late-revealed fee is a recognised dark pattern. Users can only consent to consequences they can see.

**Example:** *Wrong:* fees that appear only on the final charge screen, or a save that silently notifies 40 people. *Right:* a live subtotal with fee breakdown, and `Saving notifies 14 confirmed participants`.

## 2D. Permissions, Privacy, Trust & AI Transparency

### UX-051 — Transparent Permission Boundaries
`Must` · `All` · `P1` · evidence `code`

Hide destructive or administrative controls the user can never use. Where an action is visible but unavailable because of role or state, say why.

**Why:** Controls that can never work are clutter and invite failed attempts. An unexplained disabled control leaves users unsure whether the product is broken or they are missing something.

### UX-052 — Clean State Isolation on Context/Account Switch
`Must` · `All` · `P0` · evidence `code`

Switching account, tenant, organisation or workspace completely clears the previous context's cached private data, filters, drafts and temporary resources.

**Why:** Data from one context appearing in another is a privacy breach, and a draft or filter that leaks across leads to actions taken against the wrong account.

### UX-053 — Zero Dark Patterns (Symmetric Consent & Exit)
`Must` · `All` · `P0` · evidence `render`

Cancelling, unsubscribing, rejecting tracking and deleting an account are as easy to find and as visually prominent as opting in. They are never hidden behind guilt-inducing copy or long detours.

**Why:** Making the exit harder than the entrance manipulates users rather than serving them. It is increasingly unlawful, and it trades lasting trust for short-term retention.

### UX-054 — Data Minimization & Collection Rationale
`Must` · `Form/Flow, Auth` · `P2` · evidence `code`

Ask only for the data the current task needs. When requesting sensitive personal data (phone, ID, location, payment), give a short reason next to the request.

**Why:** Each extra field lowers completion and widens what a breach would expose. People share sensitive data willingly when they understand why it is needed.

### UX-055 — Honest System State & Demo/Example Separation
`Must` · `All` · `P1` · evidence `code`

Label sample, demo and simulated data so it can never be mistaken for live records, and never fabricate or pad metrics that were not measured.

**Why:** Users act on what the screen says. A decision made on invented or sample numbers is a wrong decision the product caused.

### UX-056 — AI / Automated Output Transparency & Human Override
`Contextual` · `AI/Assisted` · `P1` · evidence `code`

Distinguish AI-generated suggestions and inferred predictions from verified data, allow stopping an active generation, and provide direct editing, override or undo.

**Why:** Generated content can be confidently wrong. Users can only calibrate their trust if they know what was inferred, and they stay accountable for the result, so they must stay in control of it.
