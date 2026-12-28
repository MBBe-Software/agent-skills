---
name: github-maintenance
description: Audit GitHub costs and storage, perform authorized cleanup, and improve workflows when asked to reduce recurring usage.
---

# GitHub maintenance

Turn the user's maintenance request into current evidence and a completed, verifiable result. Resolve the organization, repositories and requested actions from the conversation; `MBBe-Software` is an example, not an implicit target. Use the user's language and lead with the outcome.

## Choose the relevant work

For cost/storage reports, use [billing-and-optimization.md](references/billing-and-optimization.md) to interpret billing, inspect Packages/LFS and choose useful workflow improvements. For authorized deletion, use [cleanup.md](references/cleanup.md) for retention, dependencies, exact candidate verification and execution evidence. Load the details needed for the current task.

The bundled `scripts/maintenance.py` supports `audit`, `plan` and `apply` for Actions artifacts/caches with Python 3.10+, `gh` and Linux/macOS. `audit` collects Actions inventory and billing; Packages/LFS and workflow inspection require agent judgment. The cleanup reference contains command examples. The helper's defaults are ten days and three producer runs per artifact group, not a substitute for the user's retention policy or actual release/live-version detection.

Choose a suitable approach and infer routine details from available evidence. Complete work already authorized without repeatedly requesting approval or stopping after a plan. A report request does not authorize deletion or configuration changes; a skill invocation does not grant new permissions. Ask only for a missing choice that materially changes the result, after gathering enough evidence to make it concrete. User instructions take precedence over skill guidelines within the environment's permissions and higher-priority instructions.

## Evidence and action boundaries

Use existing authentication and paginate collections. Missing access, failed API calls and rate limits are unknown data, not zero usage. Distinguish non-expired artifacts, expired metadata, caches and billed GB-hours; listed bytes alone do not establish the bill or savings. Verify current official policy when interpreting prices or allowances.

Keep live/rollback resources and the user's retained versions. Use a single deletion executor with a frozen candidate plan and recheck identities and eligibility before mutation. Reconcile ambiguous DELETE outcomes before another attempt; stop on unresolved API, identity or deletion-verification errors. Read-only investigation can continue where it helps explain the problem. The helper records progress and verifies deletion; it does not delete Packages, LFS, releases or workflow runs.

When asked to optimize workflows, check the affected artifact consumers and deployment requirements, then make the smallest useful change. When asked to schedule maintenance, use the host's scheduling mechanism with the agreed scope, retention and notification policy; installation itself starts no schedule.

## Finish

Use checks that resolve concrete uncertainty about the requested result. Once those checks pass, deliver; expand verification only for a new change, failure or unresolved concern. Delegate independent read-only analysis when useful, without competing deletion workers.

Report target and period/cutoff, meaningful before/after counts and labelled GB/GiB, verified changes, protected/skipped resources and real errors as relevant to the task. Attribute costs only as far as the evidence supports. Keep credentials, artifact contents and raw private billing snapshots out of this marketplace; execution evidence belongs in the task workspace's ignored `reports/` directory.

If a skill instruction blocks otherwise requested work, identify the exact instruction and concrete issue. State what was completed and the unresolved scope rather than adding generic warnings or repeated approval loops.
