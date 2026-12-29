# UI/UX

Four skills that review, prototype, design and fix web, mobile and desktop interfaces within an agreed scope. They work with Claude Code, Codex, Antigravity, OpenCode and Muse Code.

| Skill | What it does | What it changes |
| --- | --- | --- |
| `ui-ux-auditor` | Reviews a screen or flow from code, captures or live use, and reports findings with evidence. | Nothing in your app; written audits go to `ui-ux-audits/` |
| `ui-ux-designer` | Designs new screens, redesigns existing ones, or fixes audit findings in batches, then checks the result on screen. | Your app's code and `ui-ux-audits/` |
| `ui-ux-interview` | Goes through known problems with you, offers ways to fix each one, then applies and checks what you chose. | Your app's code and `ui-ux-audits/` |
| `ui-ux-prototyper` | Builds as many distinct, near-production HTML options as you ask for, with a page to compare them. | Only `ui-ux-prototypes/` |

A quick question gets an answer in the conversation. Larger work gets a written audit with a frozen scope, limited retries and a final human approval, so a review ends instead of growing.

Install all four together: they use each other's files and expect to sit side by side.

A usual order: prototype a new screen and pick an option, build it with the designer, audit the result, then settle the findings by interview.

## Install

Claude Code:

```text
/plugin marketplace add MBBe-Software/agent-skills
/plugin install ui-ux@mbbe-agent-skills
```

Codex:

```bash
codex plugin marketplace add MBBe-Software/agent-skills
codex plugin add ui-ux@mbbe-agent-skills
```

Muse Code:

```bash
muse plugins marketplace add mbbe-agent-skills MBBe-Software/agent-skills
muse plugins install ui-ux@mbbe-agent-skills
```

Antigravity and OpenCode read a clone of the repository:

```bash
git clone https://github.com/MBBe-Software/agent-skills
agy plugin install ./agent-skills/plugins/ui-ux
```

For OpenCode, add the full path of the skills folder to `~/.config/opencode/opencode.json` and restart it:

```json
{ "skills": ["/path/to/agent-skills/plugins/ui-ux/skills"] }
```

Any other client that reads `.agents/skills`: copy all four folders from `plugins/ui-ux/skills/` into your project's `.agents/skills/`.

## Use

```text
Take a quick look at this dialog.
Audit the checkout flow on mobile web. Do not change code.
Fix the open findings in this audit and check them on screen.
Redesign the home page with our existing brand colours.
Make 4 HTML prototypes for the new booking screen.
Go through these findings with me and fix them the way I decide.
```

## Project settings

The skills contain no rules about your project. For written audits, `audit_ui.py --setup` creates two files in it:

- `ui-ux-audits/PROJECT.md`: sizes, devices, languages, how to run the app, brand and token sources, test and commit rules. It overrides the skills.
- `ui-ux-audits/config.json`: severities, areas, labels and an optional GitHub repository for reading issue state. Links to any other tracker work without configuration.

Commands and file formats are in [audit-record.md](skills/ui-ux-auditor/references/audit-record.md). Written audits and prototypes need Python 3.10 or later; nothing else is installed. If Chrome, Chromium or Edge is present, prototypes are also checked in it.

## Credits

`ui-ux-prototyper` was written after studying three design skills: Anthropic's `frontend-design` (Apache-2.0), Google's `gemini-frontend-design` (Apache-2.0) and [taste-skill](https://github.com/Leonxlnx/taste-skill) (MIT). It contains no files from them.
