# Day 4 issues log

Format per issue: symptom, how it was troubleshooted, root cause,
resolution (with the commands or scripts used), and status.

## Issue 1: RDS rejected operations on instances still creating

**Symptom.** The guide's command sequence ran the read replica and the
failover test immediately after creating the primary; RDS refuses
operations against an instance whose status is still `creating`.

**Troubleshooting.** Read the failure against the instance lifecycle:
the calls were correct but early. The guide's sequence, not the
account or the parameters, was the problem.

**Root cause.** Missing waits in the guide's scripts.

**Resolution.** Both scripts in this folder (`day4-rds.sh`,
`day4-restore-test.sh`) use `aws rds wait` between steps so each
operation starts only when the instance is `available`. The README was
patched to match.

**Status.** Resolved.

## Issue 2: Engine version given as a bare "15"

**Symptom.** The guide pinned PostgreSQL as "15", which is not
reproducible: the exact build is whatever is current on the day.

**Resolution.** Pinned to 15.19 (verified as the latest 15.x on
2026-11-16) in the scripts and notes, so the build is reproducible
and the version is on record.

**Status.** Resolved.

## Issue 3: Failover method corrected

**What.** Deleting the primary to "test HA" would have tested the
restore path, not failover.

**Resolution.** Failover tested with
`aws rds reboot-db-instance --force-failover`, the deliberate and
reversible method; the restore path is covered separately by
`day4-restore-test.sh`. Three different tools, three different jobs:
Multi-AZ is failover, backups are recovery, a replica is neither.

**Status.** Resolved (method).
