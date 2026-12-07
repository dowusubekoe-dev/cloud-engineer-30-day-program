## Day 10 - SmartLead onto Container Apps (2026-12-01)

- What stands now, all verified live after apply: registry
  acrdereksmartlead (Basic, admin disabled) holding
  smartlead:latest; environment cae-smartlead on snet-infra
  (external); user-assigned identity id-smartlead holding AcrPull
  on the registry; app ca-smartlead, provisioning Succeeded,
  revision ca-smartlead--72w3tb3 Running and Healthy with
  1 replica. URL:
  ca-smartlead.gentlesky-1de2e824.eastus2.azurecontainerapps.io
  (/docs, /openapi.json and /health all answered HTTP 200).
  Post-apply plan is empty; the log is terraform/plan-day10.log
  and the full az containerapp show output is
  terraform/day10-containerapp-show.json.
- The internal vs external decision left open on Day 9 is settled:
  external environment and external ingress. SmartLead has to
  receive public form submissions; an internal environment would
  need a gateway in front before anything could reach it.
- Step zero the guide did not plan: the app had no Dockerfile.
  The project (_crewsite-smartlead) had app/main.py and
  requirements.txt all along; what was missing was the Dockerfile
  and .dockerignore, added there on the day. smartlead.db rides
  inside the image for now (the app creates no tables at
  startup; seed/test data only) until Day 12 moves the data
  layer to PostgreSQL.
- First apply failed on the image pull (UNAUTHORIZED) and the
  failure taught the real pattern. Two causes: the app declared
  no registry block, so the platform never knew which identity
  to pull with; and a system-assigned identity cannot hold
  AcrPull before the app exists, while Azure checks the pull
  during creation. Fix: a user-assigned identity created first,
  AcrPull granted to it, and the registry block naming it.
  Verified: the assignment is on the registry and the revision
  went Healthy on the second apply.
- Post-apply plan then wanted to replace the environment (and
  by cascade the app) on every run: Azure assigns the
  environment an infrastructure resource group at creation and
  the provider treats that API-set value as ForceNew drift.
  Settled without recreating anything: a lifecycle
  ignore_changes on infrastructure_resource_group_name (the
  reason is commented in app.tf) and workload_profile_name
  "Consumption" pinned on the app, matching what Azure runs.
  Final plan: no changes.
- Guide gaps found and patched the same day in both copies of
  week2-README.md: the ./app-src placeholder (twice, Day 10 and
  Day 13), the "already runs in Docker" claim, the one-line
  traffic_weight block (invalid HCL), and the app.tf sketch
  itself, which now shows the user-assigned identity pattern
  that actually deployed.
- A CLI session's suggestion to bring stderektfstate under
  this configuration's management was rejected: the state
  storage is never managed by the configuration whose state it
  holds.
- Cost watch: ACR Basic is about $5 a month; the app at
  min_replicas 1 bills around the clock. Day 13 revisits
  replicas with load data.
- Still open after Day 10: Day 11 (Key Vault secrets via this
  same identity, plus the Azure Policy assignment); health
  probes and a pinned image tag, deliberately deferred to the
  Day 13/14 hardening; the Day 10 drill recording (script
  filed as drill-script-day10.md; recording is mine to make).
