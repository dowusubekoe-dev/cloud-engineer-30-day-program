# Day 12 issues log

Format per issue: symptom, how it was troubleshooted, root cause,
resolution (with the commands or scripts used), and status.

Day 12 produced the week's deepest troubleshooting: the migration job
failed from 2026-12-04 to 2026-12-07 with three separate faults stacked
behind one symptom, and the first problem was that the failure could
not even be seen.

## Issue 1: The failure left no logs anywhere

**Symptom.** Job execution job-smartlead-migrate-v48cih2 (2026-12-04)
showed Failed, and that was all: the Container Apps environment has no
log destination configured (appLogsConfiguration destination null) and
rg-smartlead has no Log Analytics workspace. The Dec 4 error text is
unrecoverable. `az containerapp exec` was not a fallback: it needs a
TTY, first landed on the failed revision's pod, and mangled nested
quoting when it did connect.

**Troubleshooting.** After the same platform call failed twice, the
route changed (Derek's standing rule): run the migration image itself
in a one-off Azure Container Instance on a throwaway subnet
(snet-diag, 10.30.12.0/24) with the same Key Vault secret, where the
container's logs are retrievable. ACI creation took three attempts:
the az CLI has no --registry-identity flag for container groups, a
Docker Hub pull errored, and the ARM REST route worked
(script: day12-aci-rest.py).

**Resolution.** The diagnostic route worked and produced Issues 2-4
below. The blindness itself is fixed only partly: a log destination
for the environment that does not recreate it (diagnostic settings)
is the recorded follow-on.

**Status.** PARTLY OPEN - follow-on tracked.

## Issue 2: The Key Vault secret was not a connection string

**Symptom.** The `database-url` secret, set on 2026-12-04, was 14
characters long - not a URL at all.

**Troubleshooting.** Shape tests only (the value held in a shell
variable, never printed): length, scheme, host, database name, and
sslmode checks. The same tests caught the first correction attempt,
which had pasted the literal placeholder text where the password
belongs (the resulting value's shape was wrong by exactly the
placeholder's length).

**Resolution.** Secret re-set to the full connection string; all
shape checks passed. The secret is not Terraform-managed, so manual
correction is not reverted by applies.

**Status.** Resolved (then superseded by Issue 4's reset).

## Issue 3: Alembic could not parse a percent-encoded password

**Symptom.** The diagnostic container's traceback: ValueError -
invalid interpolation syntax, raised before any connection attempt.

**Troubleshooting.** The password contained @, percent-encoded as %40
in the URL. alembic/env.py passed DATABASE_URL through
`config.set_main_option`, which runs through Python's configparser -
and configparser treats % as interpolation syntax. An earlier local
test with a plain password had passed, masking the bug.

**Resolution.** env.py now escapes the URL (percent signs doubled)
before handing it to the config, with the reason in a comment
(script: day12-fix-envpy.py). Proven before deployment: the fixed
image ran against a local PostgreSQL whose password contained @,
encoded %40 - migration applied, `alembic current` at head
(c0d1c10f1a86). Image rebuilt into ACR (build run ch3).

**Status.** Resolved.

## Issue 4: The password did not match the server

**Symptom.** With Issues 2 and 3 fixed, the diagnostic run connected,
negotiated TLS, and PostgreSQL answered: FATAL - password
authentication failed for user "smartleadadmin".

**Troubleshooting.** Every other suspect had already been eliminated
with evidence: the driver (psycopg2-binary is in requirements), the
database (smartlead exists), DNS (the private zone resolves the
server to 10.30.8.4 inside the VNet), Key Vault access (RBAC plus the
Secrets User role verified), and stale caching (a forced job update
and fresh execution still failed). What remained was the credential
itself: the password set in the URL did not match the one the server
was created with on Dec 3-4.

**Resolution.** Derek reset both sides in one sitting on 2026-12-07:
a new letters-and-numbers admin password (saved in his password
manager; special characters avoided so URL encoding never enters it),
`az postgres flexible-server update --admin-password`, and the Key
Vault secret re-set to match. Standing warning recorded: Terraform's
postgres_admin_password variable must be given this same password on
future applies, or an apply will silently reset the server password
back.

**Status.** Resolved.

## Issue 5: The migration job kept receiving its original secret

**Symptom.** After the secret was corrected in Key Vault, fresh job
executions still failed, while the diagnostic container reading the
same vault succeeded.

**Troubleshooting.** That contrast isolated it: the job, created on
2026-12-04, was being served the secret value from its creation,
while a fresh reader got the current value.

**Resolution.** Derek recreated the job with a Terraform replace:

```bash
terraform apply -replace="azurerm_container_app_job.migrate" -var "postgres_admin_password=<NEW-PASSWORD>"
# Apply complete: 1 added, 1 changed, 1 destroyed
# (the 1 changed is the PostgreSQL server catching up to the reset)
az containerapp job start -n job-smartlead-migrate -g rg-smartlead
# execution job-smartlead-migrate-gaza96y: Succeeded
```

The run is a no-op by design (the migration was already at head); it
proves the recreated job binds the current secret, so the next real
migration runs through the proper vehicle. The replace also reconciled
an earlier CLI-side drift (live replica timeout 600 vs 300 in jobs.tf;
the recreated job follows the config).

**Status.** Resolved.

## Issue 6: Crash-looping revision ca-smartlead--0000002

**Symptom.** The revision created on 2026-12-04, ten minutes after the
original bad secret, sat in CrashLoopBackOff with a restart count of
828 and health ActivationFailed.

**Resolution.** No manual surgery: once the corrected secret was in
place, a fresh revision (ca-smartlead--dec07) was rolled; it came up
Healthy, took 100% of traffic, and the platform deprovisioned
0000002 (and the SQLite-era 0000001) on its own.

**Status.** Resolved.

## Issue 7: Attaching Log Analytics would have destroyed the environment

**Symptom.** Adding a Log Analytics workspace to fix Issue 1 produced
a Terraform plan of 4 to add, 1 to change, 3 to destroy: the
environment, the app, and the job all "must be replaced", because
azurerm 3.117 marks log_analytics_workspace_id as ForceNew.

**Resolution.** The change was reverted completely before any apply
(scripts: day12-add-logs.py, day12-revert-logs.py; configuration
verified back to its prior state). Rule recorded: do not attach Log
Analytics to cae-smartlead through Terraform. The diagnostic-settings
route is the surviving alternative and stays a follow-on.

**Status.** Resolved (avoided).
