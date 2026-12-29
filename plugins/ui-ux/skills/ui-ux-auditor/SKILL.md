---
name: ui-ux-auditor
description: Audit a web, mobile or desktop interface within a frozen scope, from code, captures or live use, and record findings that a fixer can act on. Use for UI/UX reviews, screen or flow checks and independent verification of UI fixes. Reports only; it does not edit the application. To design or fix UI, use ui-ux-designer; to decide fixes together with the user first, ui-ux-interview.
---

# UI/UX audit

Tell the user where this interface fails the people who use it, with enough evidence that someone else can fix each point without repeating your work. Report; do not repair. Application code, tests, project records and work queues stay untouched, by you and by any agent you delegate to.

## Match the size of the request

For a quick look at one screen or component, inspect it and answer in the conversation. Say what you looked at and list what you found, most important first. Create no files, and skip the profile and record steps below; the rest of this skill still applies.

Keep a written audit when the user asks for one, when it covers several screens or flows, or when someone will fix and re-check the findings later.

## Start from the project

Everything specific to a project lives in that project, in `ui-ux-audits/PROJECT.md` (surfaces, sizes, devices, languages, how to run it, design sources, checks) and `ui-ux-audits/config.json` (severities, areas, issue settings). Read both, plus the project's own agent instructions (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md` or similar). Those override this skill.

If the profile is missing, `audit_ui.py --setup` creates both files. Fill in what the repository tells you and ask only about what you cannot infer and that would change the audit.

## Freeze the scope

Write down the brief and one target for every route, role, language, surface, size and state it covers, then create the audit folder. [references/audit-record.md](references/audit-record.md) has the format and commands. After that the scope does not move unless the user changes it: a scope that grows while you look at it never finishes, and nobody can tell what was checked.

- For a whole-app request, list every screen and flow first, including dialogs, notifications and other messages outside page routes. Say which you examined and which you did not.
- A problem outside the brief goes in `expansions` with its evidence. Do not explore it further.
- Reopen an existing audit folder only when the user asks for a re-audit or a fix needs verification. The newest folder is not automatically the right one.

## Look at the real thing

Walk each flow as its user would, then trace what you saw to its component, style, text and state. If you have only a live product or a design, judge what users meet and leave the code cause open. Judge against [references/review-criteria.md](references/review-criteria.md).

- Someone must actually look at every capture. A file that exists proves nothing about how it looks.
- A still image cannot prove motion, keyboard order, focus or announcements. Operate them and note what you did and saw, or record a video. Otherwise mark them unverified.
- A narrow browser window is not evidence for a native app.
- Follow the project's rules on running tests, deploying and using devices. Reuse evidence that is still valid instead of capturing it again.
- Allow one attempt and at most two retries per failed scenario, and only after changing something that could explain the failure. Then record it as failed or unverified and move on.

You may fix your own capture scripts and test session. Do not bypass the user flow or weaken a check to get a result.

## Record findings

One finding per root cause, with a stable ID, reproduction, observed and expected behaviour, user impact, smallest fix for the cause and an observable acceptance check. Add the source location when you have the code. Mark a finding `verified` only when you reproduced it or saw it. Keep guesses, marked as such. Put broken core flows ahead of polish.

A matter of taste is not a finding. If you cannot name how a user is slowed, misled or excluded, or which project rule is broken, leave it out.

Create or edit issues only when the user authorized it, following "Issues" in the audit record reference. Keep personal data and credentials out of captures and reports. Report a serious security problem to the user privately and at once.

## Hand off and verify

Freeze the baseline once, then hand over the folder. After a repair batch, check only the repaired findings and anything the change could have affected, as set out in [references/repair-policy.md](references/repair-policy.md). When every in-scope finding is fixed, ask the user for design approval and stop.

Report in the user's language: the findings that matter most first, then what was not examined and why, then the path of the audit folder.
