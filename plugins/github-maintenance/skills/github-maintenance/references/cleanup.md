# Cleanup invariants

The human's request determines target/resource scope and age/retention policy. Do not repeatedly ask for an action already clearly authorized. If destructive scope is materially ambiguous, gather the inventory and concrete plan first; ask only for the unresolved choice. Broad cost reporting does not authorize deletion.

1. Read fresh, paginated inventory and freeze a UTC cutoff. Artifact age uses `created_at`; cache age uses `last_accessed_at`. A recently used old cache is not stale.
2. Identify consumers of retained artifacts: cross-run `download-artifact`, promotion, store upload, rollback and signed release evidence. Keep explicitly live versions and at least the user-required newest versions. The helper keeps newest three producer-run groups per name by default. Supply `--protect-id` for additional live/reference artifacts and `--protect-pattern` for project-specific names.
3. Check candidate producer runs are completed. Unrelated active workflows alone need not prevent old completed-run cleanup, but halt when dependency on a candidate is unclear.
4. Use a single mutating executor and a repository lock held across GET/DELETE/verify/final inventory. Check no other host is cleaning the same target. Never parallelize deletion workers.
5. Artifact GET verifies ID, name, creation time, size and producer run ID; DELETE must be HTTP 204; subsequent GET must be HTTP 404. A 404 during initial GET is already absent, not a deletion. For caches there is no GET-by-ID API: verify exact ID/key/ref/version in a fresh paginated list, recheck last-access time, require DELETE 204, then verify absence in a new paginated list. Cache usage can race; skip recently touched entries. Preserve unexpected outcomes and stop.
6. Write the execution journal after every item and on failures. No automatic destructive retries. Reconcile any journal entry marked `deleting` or `verification-failed` with artifact GET or cache list; do not infer absence from network/auth errors.
7. Fresh final inventory reports remaining eligible IDs and protected entries separately. Publish exact decimal bytes and labelled GB/GiB. Count only HTTP-verified deletions as deleted; snapshot differences alone are unattributed changes.

Plans expire after 24 hours. A new plan after partial execution must account for the prior journal and all unresolved DELETE outcomes. Never overwrite an execution journal with a second run. On repeated failure, stop with the exact error and remaining scope rather than looping.

Expired artifact records may be metadata retained after storage removal. Their byte fields do not prove billable bytes reclaimed. Keep listed-byte cleanup and billed savings as separate results. Protecting credential artifact names avoids accidental deletion; it does not certify these records are current/live or recommend retaining them indefinitely.

## Actions helper

Run from the skill directory. Repeat `--repo` to select several repositories; only `audit` allows omitting it to inspect the organization. The example policy is configurable to match the user's request.

```bash
python3 scripts/maintenance.py audit --org YOUR-ORG --repo YOUR-REPO --output reports/audit.json
python3 scripts/maintenance.py plan --org YOUR-ORG --repo YOUR-REPO \
  --days 10 --keep-runs 3 --output reports/plan.json
python3 scripts/maintenance.py apply --plan reports/plan.json \
  --authorized --output reports/execution.json
```

`--authorized` indicates existing user authorization; it does not grant permission. The helper defaults to ten days, protects manifest/credential/secret/signing/certificate names, and keeps the latest three producer runs per artifact name. Unique `.dockerbuild` names share one retention group. Producer runs are not release versions: identify live/rollback references and actual retained releases separately, then supply protected artifact IDs. Inspect consumers only where they affect eligibility, such as cross-run downloads or release promotion.

The plan binds repository IDs, immutable resource fields, cutoff and exclusions. The helper uses local per-repository locks; cooperating executors need the same lock directory and a single host. Recently accessed caches are skipped. HTTP failures stop mutation with a journal; read-only reconciliation can establish what happened before a fresh plan is considered. Removed Actions artifacts cannot be restored through Actions; billing updates may lag.
