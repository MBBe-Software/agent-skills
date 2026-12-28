# Review criteria

Shared by `ui-ux-auditor`, which checks these, and `ui-ux-designer`, which builds to them. Apply what fits the surface. The project's own rules and the platform's conventions win.

## Flow

- Name the user's goal, the decision that matters and the next action. If the screen does not make them obvious, that is the first finding.
- Check entry, back navigation, validation, submission, completion, interruption and recovery.
- Design loading, first-use empty, no results, error, offline, restricted and success states. Each says what happened and what to do next.
- Keep entered data after an error. Offer a retry only where repeating the action is safe, and be strict about this for payments, signatures and messages.
- Help first-time users in context, where they need it, rather than with a tour they must sit through.

## Layout and components

- Build hierarchy with alignment, spacing and type. A container needs a functional or semantic reason; cards inside cards and stacked borders, shadows and fills rarely have one.
- Remove repeated labels and descriptions, but keep form labels and accessible names.
- Where the project has tokens or shared components, a hardcoded value or a second component for the same job is a defect. Where it has none, look for the same thing done in visibly different ways instead.
- Before proposing to remove or merge a component, check every caller, role and state that uses it.
- Look at the page body separately from the shared navigation. Unstyled text, lost spacing or actions that look like labels often share one broken styling path; find it before filing each symptom.
- Check above and below the fold at every size in the project profile: clipping, overlap, horizontal overflow, long and empty values.
- Where a product ships on several platforms, compare them for the same behaviour. Keep differences that are native conventions.

## Interaction and motion

- Every action gives immediate feedback, and the final state matches what really happened.
- Exercise open, close, focus, gestures and submission at normal speed, then interrupt and repeat them. Look for jumps, flicker, lost focus, blocked input and duplicate submissions.
- Motion has a purpose and matches the rest of the product. With reduced motion on, everything stays understandable and usable.
- Judge timing and smoothness live or from a recording. Note the trigger, device, settings, and what you expected and saw.

## Accessibility

Unless the project sets another standard, check against WCAG 2.2 AA and the platform's own guidance: keyboard order, visible focus, Escape and focus return, names, roles, announcements, contrast (4.5:1 for normal text, 3:1 for large text and controls), text scaling and target size (at least 24×24 CSS px or equivalent spacing on the web, 44×44 pt on iOS, 48×48 dp on Android).

## Words

- Cover every visible or announced string: headings, buttons, hints, validation, errors, confirmations, notifications, empty states and accessibility text, in every language the product ships.
- Say what happened and the useful next step, in the terms users use. Cut filler, vague reassurance, repeated context and internal terms.
- Never show stack traces, provider messages, internal IDs, tokens or personal details.
- If the product is translated, its text belongs in the translation resources, with keys, placeholders and plurals in step across languages. Check that a fallback language is not hiding a missing translation.
- Do not rewrite content the users wrote.
- For each text problem or change, give the language, key, trigger, and old and new wording. List translations that are missing or that you could not trigger.

For each language the product ships:

- Use that language's casing rules, including where CSS or code changes case.
- Do not build sentences by joining fragments or attaching endings to a variable. Word order, plurals and suffixes differ between languages.
- Keep one level of formality throughout.
- Check buttons and tabs with the longest real translation, and that the font has every character needed.
- For right-to-left languages, check mirroring, alignment and icons with a direction.

## Behind the screen

Go only as far as the finding needs.

- Trace a wrong state from the control through client state, request and response to the boundary that is actually wrong. Do not force the UI to hide a mismatch or an authorization rule.
- Check that refresh, sign-out, reconnect and cached data leave the screen correct.
- Look for swallowed errors, missing timeouts, unlimited retries and actions that run twice. Test failures only with fakes or disposable data, one at a time, never against production.
