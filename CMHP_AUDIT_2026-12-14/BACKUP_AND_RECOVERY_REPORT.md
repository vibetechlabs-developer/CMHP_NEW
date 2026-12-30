# Backup and recovery

The Git index contains five database-like backup artifacts, a source archive and media.zip. SEC-02 lists all paths. A tracked SQL file is not a verified recovery point. Presence, names and file sizes establish neither integrity nor encryption, retention, access restrictions or recency.

No archive was opened, distributed, restored or removed. No production backup job, WAL archive, independent storage location, key management policy, signed restore evidence, approved recovery point objective or recovery time objective was verified. Recovery capability remains unknown.

## Proposed acceptance drill requiring separate approval

1. Obtain an approved backup inventory, retention rules, responsible owner and target recovery times. Identify matching database, media, application revision and secrets-management dependencies.
2. Verify encryption and integrity evidence. Select an isolated recovery destination and prevent outbound integrations. Do not overwrite development or production.
3. Have authorized operators recover the selected point and matching media. Record the newest recovered transaction and total elapsed time.
4. Compare schema, counts, FK checks, lot and issue balances, released batches, dispatch evidence, audit continuity, attachment hashes and access roles against a signed manifest.
5. Require independent quality and IT approval. Record achieved recovery point and time against approved objectives.

The synthetic QA tests created fresh databases and do not constitute a restore drill.
