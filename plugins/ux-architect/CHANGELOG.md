# Changelog

## 2.0.0

First release in the MBBe agent-skills catalog. Vaults created by 1.0.0 load unchanged.

- **Rules carry their reasons.** All 116 rules were rewritten in platform-neutral wording, each with why it exists and the weakest evidence (`code`, `render`, `interaction`) that settles it. IDs, titles, strictness, archetypes, divisions and default severities are unchanged. The Markdown rule files are the single source; `build_catalog.py` generates the catalog and a test rejects drift.
- **Three rules ask for something slightly different than in 1.0.0.** `UX-094` adds the Android target size (48×48 dp) beside 44×44 pt/CSS px. `UX-102` extends keyboard operability to screen-reader focus navigation and switch control on touch platforms. `GOV-004` accepts the layering a project declares in place of the atomic hierarchy. The evidence tags are editorial judgments and are guidance for auditors; the CLI does not enforce them.
- **Skills rewritten** around outcomes, decision boundaries and reasons instead of fixed procedures. `ux-vault` became `ux-core` and now holds the constitution as well as the CLI.
- **Evidence first.** `ux-audit` gathers running-product and image evidence before judging, hands auditors the images, checks critical findings independently, and records coverage so "no findings" can be told from "not examined". Findings can cite screenshots stored in `06_Evidence/`.
- **Project documents live in the vault.** `PROJECT.md` (profile, reference documents, rule adjustments, project rules) and `05_Design/` (design contract, component catalog, screen contracts) are scaffolded once and never regenerated. `rules add` registers project rules (`PRJ-###`) so findings can cite them. `GOV-001` and `GOV-004` now point at these locations, or wherever `PROJECT.md` says the project keeps them.
- **Hosts.** Manifests for Claude Code, Codex, Antigravity, Gemini CLI and Muse Code; no host-specific paths in the skills. `ux-fix` is excluded from implicit invocation on Codex and states its authorization boundary for every host.
- **CLI.** `rules list --full/--evidence`, `rules show` with text and reason, `rules add`, coverage import and `03_Tracker/Coverage.md`, `--screenshots`/`--screenshots-add`, coverage gaps in `status`, file locking on Windows.
