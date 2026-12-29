# Near-production quality

What separates a prototype someone can decide on from a sketch. The brief, the brand and the platform come first.

## Content and data

- Use the product's real text and data where they exist. Where they do not, write complete, believable samples: every plan with its price, every row with its fields. A design can only be judged at its real density. List the samples in the report.
- Never invent proof: customers, quotes, ratings, press or usage numbers. Never use real people's personal data.
- Keep data in one structure and render from it. Totals come from the rows, dates run in order, and a fact shown twice comes from one value. Give comparisons a baseline ("+5 on last Monday").
- Include the awkward cases: a long name, a missing value, a zero, one item, many items, the longest language.
- Name things as users do. A button says what it does and keeps that name through the flow: "Publish" leads to "Published".

## Pages and app screens are different work

**A page is read.** Write its argument first, one claim and its proof per section, and drop sections with no claim. In five seconds a stranger should know what this is, who it is for and what to do. Give one element the boldness and keep the rest quiet. Vary the composition between sections, carry the idea to the footer, and give each section its full content. Where it helps, let the visitor do one real thing: configure, calculate, compare, try.

**An app screen is worked in.** Name the one question it answers and let the largest element answer it. Put the most frequent job one click away, beside the information that prompts it. Everything important shows at least its first rows without scrolling. Name the product and the current workspace or account. Spend colour on data, status and the main action rather than on the frame. Include one element only this product would have.

- Tables: numbers right-aligned with tabular figures, units and decimals consistent, a clear identity column, real sorting and filtering if shown. On a phone, turn rows into two-line items rather than squeezing columns.
- Charts: choose the form by the question, label directly, start bars at zero, and do not rely on colour alone. Draw them from the data.
- Settings and forms: labels stay visible, limits are shown beside the field, errors appear where they can be fixed and typed values survive.

## Spacing and layout

- Choose a spacing scale (the project's, or steps of 4 or 8 px) and stay on it.
- Space shows relationship: less inside a group, more between groups, most between sections. A label sits closer to its own field than to the previous one.
- Share a few alignment edges down the whole page. Content in a row ends together, or clearly does not try to.
- Empty space is placed on purpose. A stretched card, a half-empty row or a narrow column in a wide void is unfinished.
- The phone layout is composed for the phone, not the desktop one folded up. It may rearrange information but not drop what the task needs.
- Fixed bars and floating buttons never rest on content: leave room below the last item and check mid-scroll too.
- Text stays horizontal and whole. If a block is too small for its label, put the label beside it or change the form. Plan for the longest real name instead of cutting it.

## Actions

- One primary action per view or section, visibly the strongest. Secondary actions are quieter, tertiary ones are text. The order and style stay the same on every screen.
- Destructive actions look different, sit apart from the primary one, and offer undo or a confirmation that names what will be lost.
- Give every control its default, hover, focus, pressed, disabled and busy state. Explain why something is disabled if it is not obvious.
- For choosing a mode, filter or option, use tabs, radios, a segmented control or a select, not a row of equal buttons.

## Behaviour

- Everything that looks interactive works: navigation, tabs, menus, dialogs, filters, validation and the main task from start to finish. Remove controls you do not intend to build.
- Simulate the server in the page, with short realistic delays. Do not send data anywhere, and never include a form that could collect real credentials or payments.
- Build loading, empty, no results, error, success and restricted states where they apply. Make each reachable by use where possible and always by `?state=<name>`, which the comparison page can set. Keep prototype controls out of the design itself.
- Loading keeps the final layout. An error says what failed, what is safe and what to do next.
- Motion explains a change or marks one moment. Content is visible without it, and with reduced motion on.

## Finish

- Semantic HTML, one `h1`, labels, names for icon buttons, visible focus, a logical tab order that no fixed bar covers, focus trapped in and returned from dialogs, Escape to close, live announcements for results.
- WCAG 2.2 AA contrast and target sizes. Keyboard shortcuts use a modifier or can be turned off, and never fire while typing. No horizontal scrolling from 320 px up. Text zoom to 200% still works.
- Tokens as CSS custom properties, so the chosen option can be handed over. Dark theme if the product has one.
- Fonts that really load: put files whose licence allows it in `assets/fonts`, or use a deliberate system stack. Give a close fallback. Images from the project, generated, drawn for this subject, or openly licensed and credited. No grey boxes, stretched pictures or guessed addresses. A crude drawing is worse than none: if you cannot draw the subject well, carry the idea with layout, type and data.
- One consistent icon set. No emoji as icons.
- No leftovers: console errors, dead links, placeholder text or comments about the design on the page.

## Looking at the result

Judge the picture, not the code. For each option and size, write down the answers:

1. What do you see first, and is it what the user came for?
2. Is anything cut, covered, touching or rotated? Look at the edges of the screen, under fixed bars and at the longest texts.
3. Which action is the main one, and is it stronger than its neighbours, in each row and each section?
4. Is any region empty or cramped by accident? Do edges line up and rows end together?
5. Can everything be read at arm's length, on its real background colour?
6. What would stop you from shipping this tomorrow? Fix the three worst, then look again.

## Signs of a default

Devices that appear when nobody decided. Use one only if you can say why it belongs here: a small label above every heading, a pill badge over the headline, three identical icon cards, four metric cards with a coloured icon and a made-up percentage, one accented word in the headline, numbered sections that are not steps, gradients or glass as decoration, the same fade-up on every section, cream with a serif and terracotta, near-black with one neon accent.

Removing them is only half the work. A page with nothing in their place is empty, not restrained. Fill the space with the subject: its content, its data, its pictures, at a confident scale.
