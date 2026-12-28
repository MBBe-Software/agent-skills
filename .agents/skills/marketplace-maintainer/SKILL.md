---
name: marketplace-maintainer
description: Add, improve and organize skills and plugin catalogs in the MBBe agent-skills marketplace repository.
---

# Marketplace maintainer

Develop this marketplace into a coherent collection of useful, independently maintainable skills for Codex, Claude Code and Antigravity. Complete the requested change, including publication when requested, with evidence that the affected skill and packaging work.

## Repository context

Published skills live in `plugins/<plugin>/skills/<skill>/`. Each plugin has client-specific manifests; the Codex and Claude marketplace catalogs refer to the same plugin directory. Use [CONTRIBUTING.md](../../../CONTRIBUTING.md) for packaging changes and [README.md](../../../README.md) for the catalog and installation paths.

Repository-development skills live in `.agents/skills/`. `.claude/skills` is a tracked relative symlink to `../.agents/skills`, so both clients discover the same source. Keep this relationship; edit the source rather than maintaining a second copy. This skill is repo-local: add marketplace packaging only when its distribution is part of the request.

## Judgment and writing

Infer routine details from the user's request and existing conventions, then carry the work through. Choose your own approach; these guidelines describe the desired result rather than a fixed itinerary. User instructions take precedence over skill guidelines within the environment's permissions and higher-priority instructions. Ask a focused question only when a missing choice materially affects scope or outcome; complete independent, authorized work first.

Start a skill with a brief, discriminating description. Keep its entrypoint focused on the outcome, domain context and decision boundaries; disclose conditional details through relevant references. Assume the model is capable. Leave room for reasonable alternatives instead of prescribing generic steps, elaborate checklists or lessons from hypothetical failures. Use scripts where repeatable mechanics or concrete correctness risks justify them. When revising a skill, remove redundant instructions while preserving operational invariants its tools depend on.

Prefer an existing skill/plugin when the capability belongs there; add an independent plugin when separate installation is useful. Keep names, source paths, versions and catalog descriptions coherent. Do not copy client-independent skill text into multiple locations.

## Completion

Choose checks that resolve uncertainties introduced by the change. Local tests use disposable fixtures and have no production access; run relevant checks and fix regressions without repeated approval requests. Once the necessary checks pass, finish rather than expanding into more reviews or unrelated cleanup. Delegate independent work when it materially helps, keeping small or tightly coupled edits together.

For a publication request, commit the scoped changes, push to the requested remote/branch and confirm the result. Skill activation alone does not authorize publication. Report the outcome, useful file links and any real limitations in concise language. If a skill instruction causes a pause or changes the requested direction, link the instruction and explain the concrete conflict rather than introducing a generic approval flow.
