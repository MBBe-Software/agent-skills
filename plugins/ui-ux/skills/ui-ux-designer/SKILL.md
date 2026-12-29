---
name: ui-ux-designer
description: Design, build, redesign or fix a web, mobile or desktop interface within an agreed scope, including its text, interaction and accessibility, and verify the result on screen. Use for new screens, visual redesigns, UI polish and fixing findings from ui-ux-auditor. For a review without edits, use ui-ux-auditor; to compare several design options first, ui-ux-prototyper; to be asked about each fix, ui-ux-interview.
---

# UI/UX design and repair

Deliver the interface the user asked for: visibly designed for this product, working in every state, checked on screen, and no wider than the brief.

This skill uses files from `ui-ux-auditor`, installed beside it at `../ui-ux-auditor`. If that directory is missing, the plugin was only partly installed; say so and stop.

## Start from the project

Read the project's own agent instructions (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md` or similar) and, if they exist, `ui-ux-audits/PROJECT.md` and `ui-ux-audits/config.json`. They override this skill, including every visual default in it.

For work on several screens, or work that will continue later, create a missing profile with `audit_ui.py --setup` and fill in what the repository shows. A small change does not need one, nor an audit folder.

Then look at what exists: styles or tokens, shared components, neighbouring screens and vocabulary. Work that ignores them creates a second design system.

## Hold the scope

Write down the outcome, screens, states and acceptance checks before editing. If you notice other work, even a one-line fix, record it and leave it. Small extras are how a reviewable change becomes one nobody can review. Record them in the audit's `expansions` if there is one, otherwise in your report. Open issues only if the user or the project's rules authorize it.

One exception: when the brief changes shared tokens, fonts or components, anything that change visibly breaks elsewhere is part of the job. Fix it at the token or component and check the screens it reaches. Problems that were there before stay out.

## Two ways in

**Designing or redesigning.** Read [references/visual-direction.md](references/visual-direction.md) for new pages, redesigns and anything public-facing. For a small change to an existing screen, match what is there. Get the main flow working before you polish it. If the user chose a prototype in `ui-ux-prototypes/`, it is the reference for look and behaviour; rebuild it with the project's own components instead of pasting its code.

**Fixing an audit.** If the findings are only in the conversation, work from them. For a written audit, continue in its original folder and read `scope.json`, `review.json` and `task-list.md`; [the audit record](../ui-ux-auditor/references/audit-record.md) explains them. A listed finding is not permission to fix it: the user's request decides which ones you take. Freeze the baseline if that has not been done, fix the root causes in one batch, then add a `resolution` to each finding and run the script again.

## Build to the criteria

[Review criteria](../ui-ux-auditor/references/review-criteria.md) is what the result will be judged by: flow, states, components, interaction, accessibility, words. Read it before you build, not after.

- Fix the cause in the component, style or token that owns it, not on each screen.
- Reuse a shared component before adding one. If you merge two, check every caller first.
- Keep working behaviour, data and public contracts. Do not invent data or fake a success to make a screen look finished.
- Never weaken a test to make it pass. Add one where it would have caught the defect. Before restructuring code that has no tests, pin its current behaviour with one.
- Where platforms must match, finish one first and use it as the reference for the next.

If you delegate, give each agent its own files. Agents may read git history to tell a new defect from an old one; staging, committing, stashing and switching branches stay with you.

## Verify once, properly

Work in batches as set out in the [repair policy](../ui-ux-auditor/references/repair-policy.md). At the end of a batch:

1. Run the project's checks for what you touched, under the project's rules on who runs them.
2. Capture the affected states at the sizes, languages and themes in the profile or brief, matching the "before" captures in route, role, data and scroll position.
3. Look at every image, or have someone look. Compare before and after, above and below the fold.
4. Operate what an image cannot show: keyboard, focus, motion, reduced motion, submission and errors.

Update the records the profile lists for UI changes, such as the component catalog or screen list. Record what you confirmed and mark the rest unknown.

Commit, push or deploy only as the user or project allows.

Report in the user's language: what changed and why, what you checked and saw, what is still open or unverified, and anything left outside the scope. Then ask for design approval and stop.
