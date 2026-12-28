# D4 — Visual Hierarchy, Microcopy & Mobile Ergonomics

Surface simplicity, Gestalt spacing, CTA hierarchy, semantic variants/tokens, human microcopy, and native mobile ergonomics.

Each rule gives its strictness, the archetypes that activate it, its default severity and the weakest evidence that normally settles it, then the rule, why it exists and, where it helps, an example. [constitution.md](../constitution.md) explains how to apply them.

## 4A. Visual Hierarchy, Surface Simplicity & UI Craft

### UX-077 — No Nested Cards or Stacked Borders
`Must` · `All` · `P2` · evidence `render`

Do not nest cards inside cards or stack concentric borders. Establish grouping with whitespace, alignment, typographic scale and subtle surface tone.

**Why:** Every border is a line the eye must process. Nested containers add visual weight without adding meaning and bury the content they were meant to organise.

**Example:** *Wrong:* a bordered card containing three bordered cards, each containing bordered metric boxes. *Right:* one calm surface with generous spacing, dividers only where needed and clear typography.

### UX-078 — Gestalt Proximity & Spacing Ratio
`Must` · `All` · `P2` · evidence `render`

Place related items (label and value, heading and body) closer together than unrelated groups. Spacing between groups clearly exceeds spacing within them.

**Why:** People read proximity as relationship before they read any text. Even spacing leaves it ambiguous which label belongs to which value.

### UX-079 — Single Dominant Primary CTA Hierarchy
`Must` · `All` · `P2` · evidence `render`

Allow at most one filled primary action per distinct view or panel. Give competing actions secondary, ghost or text styling.

**Why:** Emphasis works only by contrast. With several primary buttons the user has to read them all to decide; with one, the expected next step is visible at a glance.

**Example:** *Wrong:* a toolbar with three solid primary buttons `[Export] [Duplicate] [Create Order]`. *Right:* ghost `[Export]`, secondary `[Duplicate]` and one solid primary `[Create Order]`.

### UX-080 — Semantic Variant Discipline
`Must` · `All` · `P2` · evidence `code`

Variants carry meaning, not decoration. Reserve the `danger` style for destructive actions and critical errors, and never blur brand accent, success, warning and neutral states.

**Why:** Users learn a product's colour language quickly. If red sometimes means "delete" and sometimes just "notice me", the warning stops working when it matters.

### UX-081 — Never Use Color as Sole Information Carrier
`Must` · `All` · `P1` · evidence `render`

Reinforce every colour-coded status, error, required mark, category and chart series with text, an icon, a pattern or a shape.

**Why:** Roughly one man in twelve has a colour-vision deficiency, and colour also disappears in bright light, in greyscale and for screen readers. Information carried only by colour does not reach those users.

### UX-082 — Tokenized Rhythm
`Must` · `All` · `P2` · evidence `code`

Take all spacing, radii, font sizes, line heights and elevation from one semantic token scale rather than ad-hoc values.

**Why:** A shared scale is what makes separate screens look like one product, and it lets a design decision change in one place instead of hundreds.

### UX-083 — Calm Surfaces & High Signal-to-Noise Ratio
`Must` · `All` · `P3` · evidence `render`

Avoid decorative shadows, glow effects, competing accent colours and looping ornamental animation. Direct attention to the user's content and primary tasks.

**Why:** Attention is finite. Each decorative element draws some of it away from the content, and motion draws the most.

### UX-084 — Readable Typography & Measure
`Must` · `All` · `P2` · evidence `render`

Keep sustained reading text to about 50–75 characters per line with comfortable line height. Keep muted secondary text above minimum contrast and never mute critical data.

**Why:** On long lines the eye loses its place on the return sweep, and very short lines break the rhythm of reading. Low-contrast text is unreadable for many people and in many lighting conditions.

### UX-085 — Purposeful & Reducible Motion
`Must` · `All` · `P2` · evidence `code`

Use brief, functional motion only to explain spatial continuity and state change, and always honour the user's reduced-motion setting.

**Why:** Motion that shows where something came from aids understanding; anything beyond that only delays the user. For people with vestibular disorders it can cause real nausea, which is why the system setting exists.

### UX-086 — Semantic Theme Parity
`Contextual` · `All` · `P2` · evidence `render`

Implement light and dark themes by remapping semantic tokens (`canvas`, `surface`, `text`, `border`, `accent`), never by forking component trees, and preserve contrast and depth hierarchy in every supported theme.

**Why:** A theme built by remapping tokens stays consistent automatically. Forked components drift apart, and the second theme ends up with unreadable combinations nobody tested.

## 4B. Language, Microcopy & Human Communication

### UX-087 — Human Language, Zero Technical Leakage
`Must` · `All` · `P1` · evidence `code`

Never show raw database IDs, enum keys, property names, stack traces or raw protocol status codes in the interface. Format every value for people, in the user's locale.

**Why:** Internal identifiers mean nothing to users and signal that nobody designed the state they are looking at. Raw traces can also leak implementation details.

**Example:** *Wrong:* a badge reading `ORDER_STATUS_AWAITING_REVIEW` or a toast reading `Error 500: ECONNREFUSED`. *Right:* `Waiting for review` and `We couldn't reach the server. Your changes are still here — try saving again.`

### UX-088 — Action-Oriented, Predictable Labels
`Must` · `All` · `P2` · evidence `code`

Replace vague labels ("Submit", "OK", "Continue", "Click here") with verbs that name the outcome ("Create invoice", "Pause subscription").

**Why:** Users often read only the button. A label that names the outcome lets them predict what will happen without reading the surrounding text, which matters most for consequential actions and for screen-reader users moving from control to control.

**Example:** *Wrong:* `[Submit]` on a cancellation screen and `[OK]` on a billing update dialog. *Right:* `[Cancel booking]` and `[Update billing address]`.

### UX-089 — No Fake Placeholder Dash/N/A Clutter in Populated Views
`Must` · `All` · `P2` · evidence `code`

Do not fill populated views with "No data", "N/A" or "-" placeholders. Omit empty optional slots, or explain the absence once in a stable place.

**Why:** Placeholders for absent data are noise that has to be read and discarded, and they make the values that are present harder to spot.

### UX-090 — Ubiquitous Language Consistency
`Must` · `All` · `P2` · evidence `code`

Use one term for each domain concept throughout the product. Never alternate between, say, "Customer", "Member" and "Account" for the same thing.

**Why:** When the word changes, users reasonably assume the thing changed, and they look for a difference that does not exist.

### UX-091 — Text Expansion & Long-Content Resilience
`Must` · `All` · `P2` · evidence `render`

Design layouts to absorb strings 30–50% longer after localisation, long names and large numbers without overflow, overlap or broken button wrapping.

**Why:** Layouts sized to the designer's sample text break with real data and in other languages. The breakage shows up in production, in front of the users least likely to report it.

### UX-092 — No Critical Information Hidden Inside Tooltips
`Must` · `All` · `P2` · evidence `code`

Never place mandatory rules, warnings, pricing conditions or long explanations only in hover tooltips.

**Why:** Touch devices have no hover, and keyboard and screen-reader users often cannot reach tooltip content. Anything essential placed there is missing for a large share of users.

## 4C. Responsive Design, Mobile Ergonomics & Native Feel

### UX-093 — Zero Feature or Permission Loss on Narrow Screens
`Must` · `Mobile` · `P1` · evidence `render`

Narrow and mobile layouts are never a reduced version of the product. When tables become summary cards, critical values, statuses and primary actions stay fully available.

**Why:** For many users the phone is the only device. A feature missing from the small layout is, for them, simply missing.

### UX-094 — Touch Target Size & Thumb-Zone Ergonomics
`Must` · `Mobile` · `P1` · evidence `render`

Make touch targets at least 44×44 pt or CSS px (48×48 dp on Android). The absolute floor is the WCAG 2.2 minimum of 24×24 CSS px with adequate spacing. Place high-frequency navigation and primary actions within comfortable reach of the thumb.

**Why:** A fingertip covers far more area than a pointer. Small or crowded targets cause mis-taps, and controls at the far edge of a large phone need a second hand or a change of grip.

### UX-095 — Zero Accidental Horizontal Overflow & Controlled Table Scroll
`Must` · `Mobile` · `P1` · evidence `render`

Eliminate unintended page-level horizontal scrolling. Where a wide table is unavoidable, confine horizontal scroll to the table, with a fixed key column and a visible scroll cue.

**Why:** Sideways page scroll hides content and controls off-screen with no hint that they exist, and makes vertical scrolling drift.

### UX-096 — Virtual Keyboard Non-Occlusion & Input Focus Flow
`Must` · `Mobile, Form/Flow` · `P1` · evidence `interaction`

Keep the focused input and the submit action visible above the on-screen keyboard, and wire the keyboard's action key to move through the form in order and submit at the end (web `enterkeyhint`, Flutter `textInputAction`, iOS `returnKeyType`, Android `imeOptions`).

**Why:** A keyboard that covers the field being typed into, or the button needed next, forces blind typing and manual dismissal. A correct action key lets a form be completed without leaving the keyboard.

### UX-097 — Zero Hover Dependency
`Must` · `All` · `P1` · evidence `code`

Never make edit, delete or essential metadata available only on hover. Provide controls that are visible or reachable by keyboard and touch.

**Why:** Hover does not exist on touch screens and is not available to keyboard users, so hover-only controls are invisible to them.

### UX-098 — Fluid Orientation, Split-Screen & 200% Zoom Adaptability
`Must` · `All` · `P1` · evidence `render`

Adapt cleanly to continuous resizing, portrait and landscape orientation, split-screen and 200% text or zoom scaling.

**Why:** Users choose their window size, orientation and text size, often out of need. A layout that works only at the sizes it was designed for fails everyone else.

### UX-099 — Safe-Area Insets & Sticky Bar Clearance
`Must` · `Mobile` · `P1` · evidence `render`

Respect the device's safe areas (notches, home indicators, system bars) and leave enough bottom padding that fixed navigation or sticky action bars never cover the last content or list item.

**Why:** Content under a notch or system bar cannot be read or tapped, and a last list item hidden behind a sticky bar is unreachable however far the user scrolls.

### UX-100 — Native Mobile Interaction Patterns (Bottom Sheets & Edge-Swipe Respect)
`Contextual` · `Mobile` · `P2` · evidence `render`

On narrow screens prefer bottom sheets to cramped centred dialogs, and keep horizontal scrollers and carousels from conflicting with the OS edge-swipe back gesture.

**Why:** Sheets put controls where the thumb already is and follow platform convention. A carousel that captures the system back gesture breaks the navigation users rely on in every other app.

**Example:** *Wrong:* a cramped centred filter dialog with a tiny top-right `X` on a 375 px screen. *Right:* a thumb-reachable bottom sheet with a drag handle, a clear `Apply filters` footer and safe-area padding.

### UX-101 — Visible Alternatives to Hidden Gestures
`Must` · `Mobile` · `P1` · evidence `code`

Never rely on an invisible gesture (swipe to delete, long press, shake) as the only way to do something. Always provide a discoverable, accessible visible control.

**Why:** Hidden gestures are found by accident or not at all, and many users with motor impairments or assistive technology cannot perform them.
