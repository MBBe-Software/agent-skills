---
name: ui-ux-interview
description: Fix known UI/UX problems by interviewing the user first - show each finding, offer concrete ways to fix it, take their decision, then repair and verify what they chose. Use when the user wants to go through audit findings together, decide how each is solved, or be asked before UI is changed. To find problems use ui-ux-auditor; to fix without an interview use ui-ux-designer.
---

# UI/UX repair by interview

Turn a list of problems into decisions the user made with open eyes, then into fixes. You bring the evidence, the options and a recommendation; they bring what only they know: intent, brand, priorities, what their users complain about.

This skill uses files from `ui-ux-auditor` and `ui-ux-designer`, installed beside it. If either directory is missing, the plugin was only partly installed; say so and stop.

## Gather the findings

Take them from the audit folder the user names, or from the conversation. If there are none, review the screen first as `ui-ux-auditor` describes; do not interview about guesses. Read the project's own agent instructions and `ui-ux-audits/PROJECT.md` if it exists.

Before asking anything:

- Check that each finding still exists. Drop what is already fixed and say so.
- Look up whatever the code, design files or profile can answer. A question whose answer is in the repository wastes the user's patience.
- Merge findings with one cause into one question.
- Sort the rest into **clear fixes**, where any sensible person would choose the same repair (a clipped label, a missing focus ring), and **decisions**, where the answer changes what gets built.

## Interview

Use the client's question tool if it has one; otherwise ask numbered questions that can be answered with "1a, 2c".

1. **Open** with the count and the plan: how many problems, how many need a decision, how many are clear.
2. **Clear fixes come as one list** to approve together, with the chance to pull any item out.
3. **Decisions come most harmful first, up to four at a time.** Group questions about the same screen. Later questions may depend on earlier answers, so do not send them all at once.

Every question stands on its own, because the user may not have the report open:

- the screen, what happens there and who it hurts, in one or two plain sentences, with the capture if there is one;
- two to four options that really differ, each saying what the user would see and what it costs or gives up. Put your recommendation first and say why;
- "leave it as it is" or "later" when that is a reasonable answer.

Ask about outcomes, not implementation: "Should people be able to undo this, or confirm it first?", not "Toast or modal?". When options differ in how they look, show them: a small sketch, a capture or a quick HTML mock-up. When a screen needs rethinking rather than repair, offer `ui-ux-prototyper`.

Follow up only when an answer is unclear, contradicts an earlier one or reveals a constraint that changes other findings. If the user says "you decide", take your recommendation and move on. If they want to stop, stop asking and list what is undecided. New wishes that come up are noted as outside the scope, not slipped in.

## Confirm and record

Recap the decisions in one short list: what will change, what stays, what waits. Ask for one go-ahead, then do not ask again about anything already decided. If the user already told you to apply their answers directly, the recap is enough.

In a written audit, add each answer to its finding as [the audit record](../ui-ux-auditor/references/audit-record.md) describes under "Decisions". An answer that holds for the whole product ("we never use modals for confirmation") belongs in the profile's project rules; offer to add it.

## Repair and verify

Fix only what was decided, following "Hold the scope", "Build to the criteria" and "Verify once, properly" in [ui-ux-designer](../ui-ux-designer/SKILL.md) and the batches in the [repair policy](../ui-ux-auditor/references/repair-policy.md). If a chosen option turns out not to work, or costs far more than you said, return with that one question instead of substituting another fix.

Report in the user's language, one line per finding: what they decided, what changed and how you checked it. Then list what was kept, postponed, undecided or could not be verified. Ask for design approval and stop.
