# Repository conventions

Repository-development skills have one source in `.agents/skills/`. Keep `.claude/skills` as the tracked relative symlink `../.agents/skills`; do not replace it with a directory or duplicate its contents. Distributed plugin skills remain in `plugins/<plugin>/skills/`.

Use `CONTRIBUTING.md` when changing skills or packaging, and `README.md` when changing the catalog or installation behavior. Read the files relevant to the request rather than the entire repository by default.

Complete the requested scope, including push when requested. Choose checks proportional to the affected behavior; local tests use disposable fixtures and do not access production. After relevant checks pass, continue to delivery unless a concrete unresolved issue needs another check. Preserve unrelated changes and create a worktree only when explicitly requested.
