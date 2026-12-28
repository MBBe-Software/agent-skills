# Sources

Read each source cheaply and skip the ones that do not exist. Scope everything to the project and the configured `workspaces` (prefix match on paths) unless the user asked for all. "Today" means since local midnight in Europe/Istanbul (GMT+3).

## dlg workers

Jobs live in `<home>/<cli>/<job_id>/job.json`, `<cli>` ∈ `agy`, `muse`, `codex`, `ds`, `claude-headless`, `claude-bg`. Read every home that exists: `$DLG_STATE_HOME`, `$XDG_STATE_HOME/dlg-v2`, `~/.local/state/dlg-v2`, then for jobs from dlg 1.x `$XDG_STATE_HOME/dlg`, `~/.local/state/dlg`, `${TMPDIR:-/tmp}/dlg-state-<uid>`.

Useful fields: `name`, `workspace`, `created_at`, and the last entry of `turns[]`: `state`, `started_at`, `finished_at`, `last_activity_at`, `heartbeat_at`, `supervisor_pid`, `reason`, `last_step`, `options.tier`.

| `state` | Report as |
|---|---|
| `starting`, `running` | Çalışıyor; Yarım kaldı when `supervisor_pid` is dead (`kill -0`) and the turn started > 10 s ago; Sessiz when the last activity is older than `stall_min` |
| `completed`, `stopped` | Bitti (`stopped`: note "durduruldu") |
| `failed`, `timed_out` | Hata, note from `reason` |
| `orphaned` | Yarım kaldı |
| `unverified` | Yarım kaldı, note "sonuç doğrulanamadı" |

Agent column: `AGY`, `Muse`, or `Codex (<tier>)`. The note for running work is `last_step`. The tail of `progress.jsonl` in the job directory explains what a worker is doing when the note needs it.

## GitHub

Use `repos` from config, else the project's own repo (`gh repo view --json nameWithOwner`). Skip silently when `gh` is missing or unauthenticated.

- Open PRs: `gh pr list -R <repo> --state open --json number,title,createdAt,isDraft,statusCheckRollup`. A failing check makes the PR a Hata row and an alert; pending checks make it Çalışıyor; passing ones make it Sırada with the note "birleştirilmeyi bekliyor".
- Workflow runs created today: `gh run list -R <repo> --limit 10 --json databaseId,name,status,conclusion,createdAt,updatedAt,event`. A failed run superseded by a newer run of the same workflow is not an alert; show it as finished with the note "başarısız; yenisi geçersiz kıldı".
- `milestone` in config: closed/total issues of that milestone as a progress line.

## Manual work and lead rows

`notes.md` holds the goal, manual tasks and the own backlog. The lead's lines in the prompt are rows too (default agent `Claude`).

## Trackers

Use `backlog` paths from config, else discover `BACKLOG.md`, `TODO.md`, `backlog.md`, `_tmp/*TRACKER*.md`, `docs/*TRACKER*.md`, plus the own backlog in `notes.md`. A `git:<ref>:<path>` entry means committed content: `git fetch` the remote once, then `git show <ref>:<path>`.

- Checkbox lists: done = `[x]`, open = `[ ]`.
- Status tables (a `Durum`/`Status`/`State` column): classify each item row as DONE, PARTIAL, IN_PROGRESS, TODO, BLOCKED, N/A or OWNER_GATED (waits on an owner decision). Count only real item rows, not summary or total tables/rows.
- Report per tracker `done/total` (%), the reachable target `done / (total − N/A − OWNER_GATED)` (%), and the weighted share where PARTIAL/IN_PROGRESS counts as half. With `detay`, add the status distribution and a per-`##`-section breakdown.
- Open items, in file order, are the tracker's next items; the first one is shown as "sıradaki" and they fill a short table.
