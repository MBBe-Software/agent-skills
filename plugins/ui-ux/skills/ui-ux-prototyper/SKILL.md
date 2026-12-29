---
name: ui-ux-prototyper
description: Prototype a new or rethought interface as several distinct, near-production HTML options that open in a browser, with a page to compare them. Use when the user wants to see design options, alternatives, mock-ups or prototypes of a page, screen or flow before building it, including "n options". To build the chosen design into the product, use ui-ux-designer.
---

# UI/UX prototypes

Give the user real choices they can click through. Each option should look and behave like the finished product, so that choosing one is a decision about the design and not an act of imagination.

This skill uses files from `ui-ux-auditor` and `ui-ux-designer`, installed beside it. If either directory is missing, the plugin was only partly installed; say so and stop.

## Settle the brief

Read the project's own agent instructions, `ui-ux-audits/PROJECT.md` if it exists, and the existing tokens, components, fonts, assets and neighbouring screens. Then write down who uses this, the one thing they come to do, the screens and states included, the surfaces and sizes, the languages, and what is fixed (brand, content, platform).

Make exactly as many options as the user asked for; if they gave no number, make three. Every option is a full build, so if a large number would make them shallow or repetitive, say so before starting and let the user decide.

Ask only if a missing fact would make every option wrong. Otherwise state your reading in a line and go on.

## Find real alternatives

First list eight to twelve things that belong to this product and to no competitor: its objects, data, people, places, materials, words, limits and routines. Keep the list in `inventory` in `prototypes.json`. Ideas come from it. "Clean and modern" is not an idea. Neither is a costume: let the idea decide how the screen is organised, not add drawn hooks, punched holes or paper textures to it.

Then give each option one line for each of these, before writing any markup:

- **Idea**: what from the list drives it.
- **Structure**: how the screen is organised and how the user moves through it.
- **Best for** and **gives up**: who it suits and what it costs.

Options must differ in structure: a different first thing on the screen, a different path through the task, a different way of holding the information. The same layout in three palettes is one option. If two ideas or structures could swap descriptions, replace one. Test each against the nearest competitor: if it would suit them just as well, it is a category habit.

Where a brand or design system is fixed, keep its colours, type and components in every option and vary composition, flow and density. Include one option that stays close to what users already know, unless the user wants only bold ones, and make it as good as the others.

## Build each one to near-production

Read [references/production-quality.md](references/production-quality.md) for content, layout, states and finish, and [visual direction](../ui-ux-designer/references/visual-direction.md) for look. The [review criteria](../ui-ux-auditor/references/review-criteria.md) are the floor.

Write the content and sample data once, before the first option, and use the same facts in all of them. Otherwise the user compares the text instead of the design.

Work in `ui-ux-prototypes/`, outside the application code. `<skill>` is this skill's directory; run from the project root (Python 3.10+, nothing to install):

```sh
python3 <skill>/scripts/prototypes.py --init checkout --count 3 --lang en   # prints the new folder
python3 <skill>/scripts/prototypes.py --out <folder> --captures             # check the options, write index.html
```

- Fill in `prototypes.json` (`lang` is the interface language), then write `option-1.html`, `option-2.html` and so on. Each opens by double-click, with no server or build step.
- Each option keeps its own CSS and interface code. What all options share goes in `assets/`: images, font files, and one classic script holding the sample data and the simulated server. Browsers block modules on `file://`.
- Open the states with `?state=empty` and so on, and list those names in `states`. If a state only shows after an action, such as a failed save, say how to trigger it in `brief`. The comparison page then offers them and the script checks each one.
- A multi-screen flow lives inside its option, and every step can be reached by using it.
- Reproduce the project's components faithfully from their real tokens and measurements. Do not import application code.

Finish one option completely before starting the next. If you delegate, give each agent one option, the shared content and the full list of ideas so they stay apart.

## Check what you made

Run the script and fix every `FAIL`; settle or explain each `WARN`. With Chrome, Chromium or Edge installed it also opens each option and state at a desktop and a phone size (`--sizes` changes them). `--captures` saves only the first screen of the default state in `captures/`; take the rest yourself. It finds broken things, not weak design, and it does not click. So, for every option:

1. Open it at each size in the brief; by default 1440×900 and 390×844. Look at the whole page, top to bottom, and answer the questions under "Looking at the result" in the quality reference, yourself or through whoever the project assigns. Phone widths need device emulation or a narrow frame; desktop browser windows stop at about 500 px.
2. Use it: complete the main task with a pointer, again with the keyboard only, then trigger each state. Repeat a few steps while scrolled down and with a panel or form open: fixed bars, sticky panels and focus often fail only then.
3. Compare the options side by side. If two look like siblings, or one is clearly thinner than the rest, rebuild it.

Fix what you found and look again, at most three rounds. Report what still falls short.

Leave no browser or server running that you started.

## Hand over

Report in the user's language: the path to `index.html`, one line per option (idea, best for, gives up), which you would choose and why, and what is sample data or simulated. State what you did not check.

Ask which one to take forward. Mixing is fine if the result still has one structure. Record the answer in `chosen` in `prototypes.json`, and carry out requested changes on that option only. Building it into the product is a separate step with `ui-ux-designer`; the prototype is the reference for look and behaviour, not code to paste.
