# Day 12 evidence - PostgreSQL and Redis data layer

No portal screenshots were captured for Day 12; the day's proof is
operational rather than visual, and it lives in these records:

- Migration output (production): smartlead-on-azure/terraform/
  day12-migration-output.txt - "Running upgrade -> c0d1c10f1a86,
  create leads table" and "c0d1c10f1a86 (head)".
- Migration job executions: the 2026-12-04 run (job-smartlead-migrate-
  v48cih2) Failed with no logs anywhere - the environment has no log
  destination, which is itself a Day 12 finding. After the job was
  recreated, execution job-smartlead-migrate-gaza96y Succeeded.
- Revision state: ca-smartlead--dec07 Running / Healthy on 100%
  traffic; the crash-looping ca-smartlead--0000002 deprovisioned.
- API round trip: POST /api/v1/leads returned 201 and the test lead
  read back from PostgreSQL (see command-log.md).

Portal screenshots for the PostgreSQL server and Managed Redis can be
added here if the checkpoint review wants them.
