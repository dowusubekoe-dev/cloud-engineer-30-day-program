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

## Issue 8: The migration job drifted on workload_profile_name

**Symptom.** A Terraform plan with the correct password supplied still
showed one change: azurerm_container_app_job.migrate,
workload_profile_name "Consumption" -> null (Plan: 0 to add, 1 to
change, 0 to destroy).

**Detection.** Monitoring: the smartlead-watch drift check's first
ever run (2026-12-07), which drafted the issue automatically. This is
the first Day 12 issue found by tooling instead of by a human looking.

**Troubleshooting.** Read the plan diff directly: the only changed
attribute on the only changed resource was workload_profile_name.

**Root cause.** The azurerm provider records workload_profile_name as
"Consumption" in state at creation, but the Azure API reads the job
back with the attribute null on a Consumption-only environment, so
every plan proposes removing it. Same provider quirk class as the
Day 10 environment fix.

**Resolution.** Added a lifecycle ignore_changes block for
workload_profile_name to jobs.tf (script: day12-jobs-drift-fix.py),
with the reason in a comment. The next plan showed only the intended
container app change.

**Prevention.** The daily drift check stays on (smartlead-watch
--drift), so the next silent drift is drafted the morning it appears
instead of surfacing by accident.

**Status.** Resolved.
STAR: yes

## Issue 9: The local venv was missing the redis package

**Symptom.** pytest stopped at collection: ModuleNotFoundError: No
module named 'redis', raised from app/cache.py's import.

**Detection.** Test failure: the Step 5 test run, before anything was
deployed.

**Troubleshooting.** Checked requirements.txt: redis==5.2.1 was
listed (added 2026-12-03/04 for the image build). Checked the venv:
the package was not installed in it.

**Root cause.** The venv does not re-sync itself when requirements.txt
changes. The Docker image was unaffected because it installs from
requirements.txt at build time, proven the same afternoon when the
diagnostic probe imported redis successfully inside the live image.

**Resolution.** .venv/bin/python -m pip install redis==5.2.1, then
the suite passed: 13 passed.

**Prevention.** After any requirements.txt change, re-install into the
venv in the same session (python -m pip install -r requirements.txt).

**Status.** Resolved.

## Issue 10: The venv's pip script points at the project's old folder

**Symptom.** .venv/bin/pip install failed with "cannot execute:
required file not found" even though the file exists.

**Detection.** Terminal error during Step 5, reported by Derek.

**Troubleshooting.** Read the first line of .venv/bin/pip: its
shebang names the interpreter at
/home/dev-dowusubekoe/my-workspace/03-crewsite-digital-agency/...,
the project's folder name before it was renamed to
03-crewsite-digital-business-agency. The venv's python symlink is
relative, which is why python -m pytest had worked all along.

**Root cause.** venv entry-point scripts hard-code the absolute
interpreter path at creation time. Renaming the project folder
orphaned every one of those scripts.

**Resolution.** Call pip as a module instead: .venv/bin/python -m
pip, which bypasses the stale shebang.

**Prevention.** Recreate a project's venv after renaming or moving
its folder. That recreation is still owed for this project and is
recorded here so it is not forgotten.

**Status.** Resolved by workaround; venv recreation OPEN (housekeeping).

## Issue 11: Redis has no private endpoint

**Symptom.** Design finding during Step 5, not an outage: redis-smartlead
has no private endpoint and its public network access is Enabled. The
app reaches it at redis-smartlead.eastus2.redis.azure.net:10000 over
TLS with the cluster access key.

**Detection.** Design review before wiring the cache: az resource
show on the cluster (publicNetworkAccess Enabled) and an empty
private-endpoint list for the resource group.

**Troubleshooting.** Proved the public path works end to end before
depending on it: a diagnostic container in snet-diag running the real
app image connected over TLS and completed PING and a set/get round
trip (script: day12-redis-probe.py).

**Root cause.** The cluster was created by CLI on 2026-12-04 with
defaults (cache.tf); no private endpoint was ever configured.

**Resolution.** Accepted for Day 12's scope: TLS plus the access key,
with the key held in Key Vault and delivered to the app as a secret
reference, the same pattern as the database URL. Closed on
2026-12-08 as the Day 13 addendum: private endpoint pe-redis-smartlead
in snet-endpoints with the privatelink.redis.azure.net zone and VNet
link (Terraform, redis-private-endpoint.tf), the private path proven
from inside the VNet (resolution to 10.30.4.4, PING true), then
public network access set to Disabled and the full Step 5 sequence
re-verified end to end (terraform/day13-redis-private-verify-output.txt
in smartlead-on-azure). Two findings surfaced on the way: Issues 14
and 16.

**Prevention.** The architecture review is now a checklist question
for any new data service: does it sit private inside the VNet like
PostgreSQL does? If it ships public for speed, the gap is logged the
same day, not discovered later.

**Status.** Resolved 2026-12-08.

## Issue 12: The ACR build warns about pip as root; the app runs as root

**Symptom.** The ACR build printed pip's root-user warning (and a pip
upgrade notice).

**Detection.** Build output review during the Step 5 deployment.

**Troubleshooting.** Traced the warning to the image build, where pip
installs requirements as root inside the throwaway build container.

**Root cause.** The python:3.12-slim base runs as root and the
Dockerfile has no USER instruction, so both the build and the running
app operate as root.

**Resolution.** The warning itself needs none: inside a build
container there is no system package manager to conflict with, and
every SmartLead image has been built this way. Assessed 2026-12-07:
no impact on the Step 5 build or deployment.

**Prevention.** The real item is the runtime: add a non-root USER to
the Dockerfile. That is the non-root hardening first noted on Day 11
and it is still not done.

**Status.** Warning closed as harmless; non-root image hardening OPEN.

## Issue 13: The cache keycheck could not have worked as designed

**Symptom.** day12-redis-keycheck.py, run twice on 2026-12-07. First
run: the diagnostic container sat in Waiting through all 24 polls
(six minutes), the script then crashed fetching logs from the
not-ready group (ContainerGroupDeploymentNotReady) and exited
without deleting it. Second run: the container started after about
five minutes in Waiting and completed with exit code 0, but read
leads:all exists: 0, ttl: -2.

**Detection.** Derek's terminal output from the first run, plus
Muse's parallel run and log for comparison.

**Troubleshooting.** Compared the two runs line by line. The second
run's timeline was the tell: the populating GET happened before the
container group was created, and the container then spent about five
minutes in Waiting before it could read the key. Five minutes
against a 60-second TTL means the key had expired on schedule long
before the read. The first run's crash was separate: the logs call
assumed the group was ready, and the exception skipped the cleanup
step entirely.

**Root cause.** Two stacked flaws. Method: the check observed a
60-second-lived key from a separate process whose own start latency
that day was roughly five minutes, an order of magnitude longer than
the thing being observed. Robustness: the script treated a
not-ready group as fatal and let the crash bypass its own cleanup.

**Resolution.** Replaced the checker with day12-step5-verify.py,
which runs the entire proof inside one container run, back to back:
clear the key, GET the leads, assert the key exists, POST a lead,
assert the key is gone (invalidation), GET again and assert the new
lead is visible. The new script polls for up to ten minutes, retries
the log fetch, and deletes its group on every path.

**Prevention.** Verification design rule, recorded for future
diagnostics: the observer's latency must be well below the lifetime
of the thing observed; when it cannot be, move the whole sequence
into a single process. Diagnostic scripts must tolerate not-ready
states and must always clean up after themselves.

**Status.** Resolved (checker replaced; the end-to-end result is
recorded in the day-12 notes).

## Issue 14: The private endpoint exposed Redis cluster topology and broke the plain client

**Symptom.** With public access disabled, the Step 5 verifier's first
Redis command failed: ResponseError: MOVED 8913 10.30.4.4:8500. The
app's cache silently stopped working at the same moment; the API kept
answering 200 from PostgreSQL because the cache fails open.

**Detection.** The verifier re-run, deliberately used as the proof
after the network change. Nothing user-visible failed; without the
re-run this would have shipped as a silent dead cache.

**Troubleshooting.** Read the redirect: slot 8913 lives on shard port
8500 at the private endpoint address. Azure Managed Redis runs OSS
cluster mode; over the public endpoint it presented a single entry
point the plain client could use, but through the private endpoint
the cluster announces its real topology and expects the client to
follow MOVED redirects to per-shard ports (10000 entry, 8500+ shards).

**Root cause.** app/cache.py and the verifier used redis-py's plain
client, which cannot follow cluster redirects. The client choice was
made against the public endpoint's behavior and never retested
against the private path.

**Resolution.** Switched both to redis.cluster.RedisCluster, which
discovers and follows the topology (script: day13-cluster-client-fix.py).
13 app tests pass; image rebuilt (ACR run ch5, digest aa282b6b);
revision ca-smartlead--day13fix rolled; the verifier then passed all
six steps with public access off.

**Prevention.** A client library is part of the network design: when
the path to a service changes (public to private, endpoint to
endpoint), re-run the end-to-end verifier before calling the change
done. PING is not proof; it is slotless and answers on any node.

**Status.** Resolved 2026-12-08.
STAR: yes

## Issue 15: The private-path proof script failed twice on its own flaws

**Symptom.** The first run of day13-redis-dns-check.py died at
provisioning (MissingIpAddressPorts: a VNet container group must
declare its ports) and the failure sat unread in a detached log for
about four hours. The second run read the group's first state,
Pending, as failure and exited without waiting or cleaning up; the
container then succeeded on its own and its logs held the proof
(resolution to 10.30.4.4, PING true).

**Detection.** Read-back of the script's own log when the next step
was requested; then the container group's state and logs checked
directly.

**Root cause.** Two authoring flaws: a required REST field omitted,
and an early-state check written as if the first response were the
final one. The Step 5 verifier already polls until Terminated; the
new script did not reuse that discipline.

**Resolution.** Ports added; the proof recovered from the succeeded
container's logs; the group deleted by hand.

**Prevention.** Diagnostic scripts poll to a terminal state, always
clean up, and their logs are read before any result is reported.
A detached script's silence is not a result.

**Status.** Resolved 2026-12-08.

## Issue 16: az containerapp update with an unchanged template is a silent no-op

**Symptom.** After rebuilding the image under the same :latest tag,
az containerapp update returned success JSON, but the app kept
running the old image: the latest revision was still
ca-smartlead--0000003, created the day before.

**Detection.** Verification after the update: the revision's
createdTime predated the rebuild. The success output alone would
have been believed.

**Root cause.** Container Apps creates a new revision only when the
template changes. The image string was identical (:latest), so there
was nothing to roll, and the command had no reason to say so.

**Resolution.** Re-ran the update with --revision-suffix day13fix,
which forces a new revision (ca-smartlead--day13fix, Healthy, 100%
traffic) that pulls the current :latest, without changing the
template Terraform manages.

**Prevention.** After any deploy command, verify the revision name
and createdTime moved. A mutable tag plus an unchanged template is
not a deploy. (The Day 13 pipeline removes the class: it tags images
with the commit SHA, so every deploy changes the template.)

**Status.** Resolved 2026-12-08.
