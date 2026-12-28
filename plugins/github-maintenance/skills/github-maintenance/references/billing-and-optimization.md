# Billing and recurring cost reduction

## Current evidence

Read organization identity/plan and repository list. Enhanced billing commonly uses:

```bash
gh api --method GET 'organizations/ORG/settings/billing/usage/summary?year=2026&month=10'
gh api --method GET 'organizations/ORG/settings/billing/usage?year=2026&month=10'
```

Use the requested billing period or current UTC month. Legacy `/orgs/ORG/settings/billing/actions` endpoints can return 410. Follow current official API documentation rather than treating retirement as zero cost. Check whether the usage endpoint actually supplies repository/day granularity; a monthly aggregate row's `repositoryName` must not be mistaken for the entire organization's cost attribution. Validate totals before ranking repositories. Record inaccessible budgets separately.

Artifact and cache lists are diagnostic inventories, not billing statements. Report expired and non-expired records separately. A 0.5 GB alert may express normalized GB-hours consumed over the billing cycle; verify the cycle/discount denominator before converting it. Avoid using a fixed 30/31-day denominator without current account evidence.

Hosted job minutes, runner OS/SKU and net discounts determine charges. Workflow wall time includes waiting and parallel jobs and cannot estimate billed minutes reliably. Self-hosted runners still have infrastructure/maintenance costs even if the GitHub billing line is zero. Count failures, startup failures and reruns by workflow, but don't assume cancelling old runs saves money already spent.

## Packages and LFS

Paginate package types and versions. Percent-encode the full package name as one path segment, including `/`. Preserve tags, newest user-required versions, known live/rollback digests and transitive OCI manifest dependencies. Untagged does not mean orphan: image indexes reference platform manifests and attestations. Inspect registry manifests with existing credentials, without writing tokens to logs or command arguments. REST version counts and summed layer sizes are not deduplicated storage charges.

Inspect billing `git_lfs` rows, `.gitattributes` and pointer files. Absence in the default branch is not proof that historical/orphan LFS objects do not exist. Never rewrite history or delete/recreate repositories to reclaim storage without explicit scope and recovery evidence.

## Prioritize by actual spend

- Shorten test/debug artifact retention (often 7–14 days); keep production rollback contracts separately.
- Upload failure evidence when useful; cross-job/cross-run build outputs still need uploading on success.
- Docker build actions can upload `.dockerbuild` records implicitly. Consider `DOCKER_BUILD_RECORD_UPLOAD=false` or shorter record retention where no consumer needs them.
- Reduce duplicate push/PR jobs and add changed-path gates. Verify required branch checks still complete.
- Cancel superseded CI with concurrency. Do not cancel production migration/release jobs mid-flight indiscriminately.
- Reduce cron frequency only after checking the purpose (e.g. inactivity shutdown guarantees).
- Measure BuildKit `mode=min` versus `mode=max`; smaller caches can increase rebuild time. Keep lockfile-driven dependency cache keys and bound branch churn.
- Preserve working self-hosted routing; verify labels/capacity before rerouting hosted jobs.
- Report budget/overage stop settings as observations; change them only when the user requests it.

Git repository binaries/evidence increase clone/build time, but ordinary Git repo size should not be reported as Actions storage or LFS cost. Recommend keeping generated evidence outside Git only when its consumers and retention requirements allow it.

Sources: [GitHub billing usage API](https://docs.github.com/en/rest/billing/usage), [Actions billing](https://docs.github.com/en/billing/managing-billing-for-your-products/managing-billing-for-github-actions/about-billing-for-github-actions), [Actions cache management](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manage-caches), [Packages REST](https://docs.github.com/en/rest/packages), [Docker build record settings](https://github.com/docker/build-push-action#environment-variables). Verify current policies before price/allowance claims.
