---
name: progress-watch
description: Periodically report progress of work in the current project (dlg agy/muse/codex workers, the lead's own background tasks, GitHub PR/CI/workflow runs, manual tasks, backlog/goal progress) as a fixed Turkish table in GMT+3 with a delta against the previous report. An independent sub-agent investigates and writes each report; alerts on failures/stalls and stops when work is finished. Use for /progress-watch or requests to track or monitor task progress on a schedule or once.
---

# progress-watch

Recurring progress reporter for one project: the current working directory unless the user names another. Invoked as `/pw:progress-watch` from the plugin (`/progress-watch` below). The user's explicit instructions override this skill.

Each report is produced agentically by an independent sub-agent that reads the sources itself, compares with the previous report and writes the next one. There is no collector script; consistency comes from the fixed format in [references/report-format.md](references/report-format.md) and the state files.

## Invocation forms

| Input | Action |
|---|---|
| `/progress-watch` or `/progress-watch 10m` / `5m` / `1h` | Start watching (default **10m**). |
| `… model=<sonnet\|haiku\|opus>` | Report sub-agent model, saved in state (default `sonnet`). |
| `/progress-watch once [detay]` | One report, no schedule. `detay` adds tracker distributions and per-section breakdown. |
| `/progress-watch stop` | Stop the schedule. |
| `/progress-watch goal "<text>"` / `goal --clear` | Set/clear the goal. |
| `/progress-watch add "<title>" [agent] [durum]` / `done <title>` / `rm <title>` | Manage manual tasks. |
| `/progress-watch backlog "<item>"` / `check "<text>"` | Add / tick an own backlog item. |
| `/progress-watch config key=value` | Sources and preferences: `workspaces`, `repos`, `backlog`, `milestone`, `stall_min` (default 10), `model`. |
| `/progress-watch tick <project>` | Internal: one scheduled report. |

Goal, manual tasks, backlog and config are edits to the state files described in [references/report-format.md](references/report-format.md); make them directly and confirm in one line.

## State

`~/.local/share/progress-watch/<slug>/` where `<slug>` is the absolute project path with every non-alphanumeric run replaced by `-`; use `<project>/.progress-watch/` instead when that directory exists. Files: `state.json` (config, cron id, previous rows/progress/alerts, idle streak), `last-report.md`, `notes.md` (goal, manual tasks, own backlog). Never write into the project otherwise.

## Report (each tick or `once`)

1. Collect what only you know: your running background tasks/sub-agents and queued next steps, as short lines `görev | durum | agent | başlangıç | not`. Use stable titles so deltas match across ticks.
2. Spawn **one independent sub-agent** with the saved model (default `sonnet`), foreground. Its prompt gives the project path, state directory, the `<skill-dir>` references to read (`references/sources.md`, `references/report-format.md`), your lines from step 1, `detay` if requested, and the current time. It must stay read-only toward the project and sources, write only `state.json` and `last-report.md`, and return the report plus its marker line. Without a sub-agent facility, do the same work yourself.
3. Show the report as returned, without the marker line. Add at most one sentence of your own when an alert needs a decision.
4. Act on the marker `<!-- pw: active=… changed=… idle_streak=… new_alerts=[…] -->`:
   - `new_alerts` non-empty: send a push notification when the client offers one (one line, < 200 chars, actionable fact first) and react as lead, e.g. continue a failed dlg job per its skill when the fix is clear.
   - `idle_streak >= 2`: stop the schedule as in **Stop**, notify "progress-watch durdu: tüm işler bitti", and say so.

## Start

Resolve the project path and interval (`\d+[mh]`, default 10m; round to a cron-expressible value and say so). Save an explicit `model=` in `state.json`.

- **Claude Code:** load `CronCreate`/`CronDelete`/`PushNotification` via ToolSearch if deferred. `CronCreate` recurring, cron `*/N * * * *` (minutes) or `0 */H * * *`, prompt `<command> tick <abs project path>` where `<command>` is the form the user invoked. Save the job id as `cron_id` in `state.json`. Tell the user the job id, cadence, 7-day auto-expiry and that it lives only in this session.
- **Other clients:** use the client's own scheduler or recurring-task facility the same way if it has one; otherwise explain that only `once` reports are available and produce one.

Then run one report immediately.

## Stop

Delete the saved `cron_id` with the scheduler that created it (in Claude Code `CronDelete`, or find it with `CronList`), clear `cron_id` and `idle_streak` in `state.json`, confirm.

## Notes

- Scheduled prompts fire only while the session is idle; after missed ticks report once for "now" and mention the gap. Δ always compares with the last written report.
- Never print secrets; notes come from task metadata, not from file contents or logs.
