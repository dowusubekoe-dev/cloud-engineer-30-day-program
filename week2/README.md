# Week 2 — Azure + IaC: SmartLead on Azure (Days 8–14)

My execution guide for Week 2, updated as I go, same as Week 1.
Master program document: `cloud-engineer-30-README.md` (goal files) and
the Week 1 README in `week1/`. This file is the Week 2 working copy;
the master copy lives in the goal files as `week2-README.md`.

**Week checkpoint (2026-11-14 Plan Update):** SmartLead running on Azure
Container Apps, deployed by Terraform (azurerm) from its own repo, with a
VNet, private endpoints, Key Vault secrets delivered by managed identity,
one Azure Policy, a PostgreSQL + Redis data layer, a GitHub Actions
deployment, and Scaling Write-Up v1. SmartLead's real data stays local;
Azure gets seed/test data only.

## Where Week 2 lives

- Course folder: `week2/` in the cloud-engineer-30 course repo (WSL).
- Working repo for the week: `week2/smartlead-on-azure/` (its own GitHub
  repo: https://github.com/dowusubekoe-dev/smartlead-on-azure).
- How the repos fit (decided 2026-11-27): this program repo is the
  showcase journal, the day-by-day record. The smartlead-on-azure
  repo holds the deployment itself (Terraform, pipeline, write-ups).
  The SmartLead application code stays in its own repo
  (crewsite-smartlead, private). The course repo's .gitignore
  excludes the nested smartlead-on-azure folder; the links here and
  in that repo's own README are how the pieces point at each other.
- `week2/day08-azure-foundations/` holds material from the superseded
  original Day 8 (Entra ID foundations). Left untouched as archive; the
  current Day 8 below supersedes it.
- `week2/notes/aws-to-azure.md`: my AWS-to-Azure translation notes.

## Standing rules for the week

- Billing alerts on before building (verified below, 2026-11-27).
- Check existing state first and verify every change live before
  building on it (standing rule, 2026-11-15).
- Tear down paid Azure resources the same day unless a step says
  otherwise. The tfstate storage account is state infrastructure and
  stays.
- Screenshots: landscape, viewport 1600 px wide or more, PNG, with the
  subscription ID masked in anything published.
- This README gets updated the same day a gap or error is found, in
  both copies (standing rule, 2026-11-15).

## Preflight record — checked live 2026-11-27 before Day 8

- Azure CLI in WSL: 2.92.0.
- **My default subscription is the wrong one.** `az account show`
  returns a different subscription, and calls against it fail with
  SubscriptionNotFound. The program subscription is the one whose ID
  starts `c6172d8a`. Day 8 Step 0 sets it. (This sign-in can also see
  other subscriptions, including a cohort demo subscription; none of
  them are mine to build in.)
- Budgets on the program subscription: **monthly-guard, $10/mo, Cost**
  is in place, and a second $10 budget named `azure_user` also exists.
  The Week 2 billing-guard rule is satisfied; no new budget needed.
- Resource groups on the subscription: none. `rg-smartlead` does not
  exist yet; Day 8 creates it.
- Resource providers on the subscription: Microsoft.Resources is
  Registered. **Microsoft.Storage is NotRegistered** (this is why the
  storage name check failed with SubscriptionNotFound), and
  Microsoft.App is also NotRegistered. Day 8 Step 0 registers both.
- Terraform in WSL: v1.7.0 (backend.tf requires >= 1.6). Good.
- **Terraform was being hijacked by leftover environment variables.**
  My .bashrc exported ARM_SUBSCRIPTION_ID and ARM_TENANT_ID pointing
  at a cohort-era subscription and tenant, plus a service principal's
  ARM_CLIENT_ID and ARM_CLIENT_SECRET. The azurerm provider reads
  those variables before it ever looks at the az CLI login, so my
  first `terraform init` targeted the wrong subscription and failed
  with SubscriptionNotFound, even though every az command was
  correct. Fix applied 2026-11-27: the whole ARM_* block in .bashrc
  is commented out (backup kept), so Terraform now authenticates
  through my az CLI login, like this guide assumes. A terminal that
  is already open keeps the variables until they are unset; Step 0
  covers that.
- `week2/smartlead-on-azure/` exists but is empty, and is not yet a
  git repo. Day 8 creates `terraform/` inside it; git init is part of
  the Day 8 close-out, and the GitHub remote gets created separately.
- Storage account name `stderektfstate`: availability not yet
  confirmed. Confirm in Day 8 Step 0 after the subscription is set and
  Microsoft.Storage is registered. If taken, pick a new name and use
  it in BOTH the create command and backend.tf.

---

## Day 8 — Azure refresh + Terraform on Azure

**Goal:** azurerm Terraform with remote state, planning cleanly against
my subscription: `terraform init` succeeds on the azurerm backend and
`terraform plan` returns an empty plan.

**Step 0 — fix the subscription and providers first (added 2026-11-27;
the original guide assumed the right subscription was already active):**

```bash
# Clear any inherited ARM_* variables first: in a terminal that has
# been open a while they can point Terraform at the wrong
# subscription (see the preflight record above).
unset ARM_CLIENT_ID ARM_CLIENT_SECRET ARM_SUBSCRIPTION_ID ARM_TENANT_ID
SUB=$(az account list --query "[?starts_with(id, 'c6172d8a')].id | [0]" -o tsv)
az account set --subscription "$SUB"
az account show --query "{name:name, id:id}" -o table
# The id shown must start c6172d8a. If the query returned nothing,
# stop and sort the sign-in before creating anything.
az provider register -n Microsoft.Storage
az provider register -n Microsoft.App
az provider show -n Microsoft.Storage --query registrationState -o tsv
# Wait until it reads Registered (a few minutes). Microsoft.App is for
# Day 10's Container Apps; registering now means no wait then.
az storage account check-name --name stderektfstate
# nameAvailable must be true before Step 1.
```

**Step 1 — resource group and remote state storage:**

```bash
az group create -n rg-smartlead -l eastus2
az storage account create -n stderektfstate -g rg-smartlead -l eastus2 --sku Standard_LRS --min-tls-version TLS1_2
az storage container create -n tfstate --account-name stderektfstate
```

**Step 2 — backend.tf** (staged at
`week2/smartlead-on-azure/terraform/backend.tf` from the Day 8 prep
package):

```hcl
terraform {
  required_version = ">= 1.6"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.100"
    }
  }
  backend "azurerm" {
    resource_group_name  = "rg-smartlead"
    storage_account_name = "stderektfstate"
    container_name       = "tfstate"
    key                  = "smartlead.tfstate"
  }
}

provider "azurerm" {
  features {}
}
```

**Step 3 — init and plan:**

```bash
cd week2/smartlead-on-azure/terraform
terraform init && terraform plan   # empty plan is the day's bar
```

**Close-out:** screenshots per `screenshots.md` (staged in
`week2/smartlead-on-azure/`), fill in `notes.md`, record the drill
(the drill script, kept locally), git init and commit
backend.tf + notes in the smartlead-on-azure repo.

**Learn:** Microsoft Learn AZ-104 refresh (VNets, private endpoints)
and the Container Apps docs (environments, ingress, revisions, scale
rules).
**Drill:** "Walk me through VNet design for a three-tier app on Azure,"
from my bootcamp three-tier project.

**Status (2026-11-27):** Complete, except my drill recording.
Steps 0 and 1
done: the subscription is set, rg-smartlead and the tfstate storage
are created in eastus2. My first `terraform init` failed with
SubscriptionNotFound (the ARM_* variables in the preflight record
above); after unsetting them, init succeeded on the azurerm backend
and the state blob sits in the tfstate container. `terraform plan`
verified empty twice, my run and a fresh-shell re-run; the re-run
output is saved in the repo as terraform/plan-day8.log, and notes.md
is filled in. The GitHub repo `smartlead-on-azure` is created
(public) and pushed (e371d5b: backend.tf, lock file, notes,
screenshots list, drill script, .gitignore; 6fc0a3c: repo README).
The first push attempt was rejected because `git add .` swept in
`terraform/.terraform/` (the 222 MB provider binary is over GitHub's
100 MB file limit); fixed with a .gitignore and an amended commit.
Portal evidence is saved in the repo's screenshots/ folder (five
PNGs, subscription and tenant IDs blurred in the committed copies);
screenshots.md records what each one shows.

---

## Day 9 — Network first

**Goal:** the network in Terraform before any app lands on it.

**Target architecture:** the design and diagram are filed in the
smartlead-on-azure repo (`docs/architecture.mmd`; the design
document is `docs/architecture.md`). CIDR decision SETTLED
2026-11-29: build the sketch below, VNet 10.30.0.0/16 with the
/23 delegated infra subnet and the /24 endpoints subnet. The
10.0.0.0/16 four-/24 design in the filed architecture was
superseded (its /24 app subnet cannot host a Container Apps
environment, which needs a dedicated /23 or larger); the repo
diagram was updated to match at Day 9 close-out (2026-11-30).

`network.tf` (core resources; extend with NSG rules per tier):

```hcl
resource "azurerm_virtual_network" "main" {
  name                = "vnet-smartlead"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  address_space       = ["10.30.0.0/16"]
}
resource "azurerm_subnet" "infra" {  # Container Apps environment subnet (delegated, /23 minimum)
  name                 = "snet-infra"
  resource_group_name  = azurerm_resource_group.main.name
  virtual_network_name = azurerm_virtual_network.main.name
  address_prefixes     = ["10.30.0.0/23"]
  delegation {
    name = "aca"
    service_delegation {
      name    = "Microsoft.App/environments"
      actions = ["Microsoft.Network/virtualNetworks/subnets/join/action"]
    }
  }
}
resource "azurerm_subnet" "endpoints" {
  name                 = "snet-endpoints"
  resource_group_name  = azurerm_resource_group.main.name
  virtual_network_name = azurerm_virtual_network.main.name
  address_prefixes     = ["10.30.4.0/24"]
}
```

Add: NSGs per subnet, a Private DNS zone for PostgreSQL
(`privatelink.postgres.database.azure.com`) linked to the VNet, and the
private endpoint on Day 12. Decide internal vs external Container Apps
environment and write the trade-off in the repo README.

**Prove it:** network diagram in the repo (extend the bootcamp
three-tier diagram).
**Drill:** "How do private endpoints change how an app talks to its
database?" (DNS resolves to a private IP; traffic never leaves the
VNet; public access can be disabled outright.)

**Status:** Applied and verified 2026-11-30: rg-smartlead imported into Terraform; VNet, subnets, NSGs, and the PostgreSQL Private DNS zone live; post-apply plan empty (terraform/plan-day9.log in smartlead-on-azure). Still open: the drill recording. The internal vs external Container Apps environment decision was made 2026-11-30: external (Day 10 builds on it).

---

## Day 10 — SmartLead onto Container Apps

**Goal:** my FastAPI app running on the platform the target roles name.

The app code and the deployment live in separate repos, and the
image work happens in the app repo first. SmartLead's code is in
`03-crewsite-digital-business-agency/_projects/_crewsite-smartlead`
(`app/main.py`, `requirements.txt` at its root); smartlead-on-azure
holds only the Terraform and the proof, and references the finished
image by name. Correction to the original guide: SmartLead did NOT
already run in Docker — the project had no Dockerfile at all. Step
zero, in `_crewsite-smartlead`, is adding two files.

`Dockerfile`:

```dockerfile
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

`.dockerignore`:

```
.git
.env
.env.*
__pycache__
*.pyc
.venv
.pytest_cache
test_smartlead.db
frontend/node_modules
```

Notes on the choices: `.env` never enters the image (Day 11's rule,
applied from the first build). `smartlead.db` is deliberately NOT
ignored: the app creates no tables at startup, so the image carries
the file — seed/test data only — until Day 12 moves the data layer
to PostgreSQL and the file leaves the image. The image runs as root
for now; non-root hardening rides with Day 11.

With those two files in place, create the registry, then build the
image in Azure from the app repo folder (the `.` is the build
context — the original guide's `./app-src` was a placeholder for
this folder):

```bash
az acr create -n acrdereksmartlead -g rg-smartlead --sku Basic --admin-enabled false
cd ~/my-workspace/03-crewsite-digital-business-agency/_projects/_crewsite-smartlead
az acr build --registry acrdereksmartlead --image smartlead:latest .
```

`app.tf` (essentials, as deployed 2026-12-01):

```hcl
# app.tf — create this file in cloud-engineer-30, at
# week2/smartlead-on-azure/terraform/, beside backend.tf and
# network.tf. NOT in _crewsite-smartlead: that repo holds the app
# code and the Dockerfile only. All Terraform lives here.
resource "azurerm_container_app_environment" "main" {
  name                     = "cae-smartlead"
  location                 = azurerm_resource_group.main.location
  resource_group_name      = azurerm_resource_group.main.name
  infrastructure_subnet_id = azurerm_subnet.infra.id

  # Azure assigns the environment an infrastructure resource
  # group at creation; the provider treats that API-set value as
  # ForceNew drift, so every plan wants to replace the
  # environment (and the app by cascade). Ignore it.
  lifecycle {
    ignore_changes = [infrastructure_resource_group_name]
  }
}
resource "azurerm_container_app" "smartlead" {
  name                         = "ca-smartlead"
  container_app_environment_id = azurerm_container_app_environment.main.id
  resource_group_name          = azurerm_resource_group.main.name
  revision_mode                = "Single"
  workload_profile_name        = "Consumption"
  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.smartlead.id]
  }
  registry {
    server   = "acrdereksmartlead.azurecr.io"
    identity = azurerm_user_assigned_identity.smartlead.id
  }
  template {
    min_replicas = 1
    max_replicas = 3                       # revisited on Day 13 after load data
    container {
      name   = "smartlead"
      image  = "acrdereksmartlead.azurecr.io/smartlead:latest"
      cpu    = 0.5
      memory = "1Gi"
    }
  }
  ingress {
    external_enabled = true
    target_port      = 8000
    traffic_weight {
      percentage      = 100
      latest_revision = true
    }
  }
}
data "azurerm_container_registry" "main" {
  name                = "acrdereksmartlead"
  resource_group_name = "rg-smartlead"
}
resource "azurerm_role_assignment" "acr_pull" {
  scope                = data.azurerm_container_registry.main.id
  role_definition_name = "AcrPull"
  principal_id         = azurerm_user_assigned_identity.smartlead.principal_id
}
resource "azurerm_user_assigned_identity" "smartlead" {
  name                = "id-smartlead"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
}
```

The identity is user-assigned and created BEFORE the app, on
purpose. The first apply used a system-assigned identity and
failed the image pull with UNAUTHORIZED: no `registry` block
told the platform which identity to pull with, and a
system-assigned identity cannot hold `AcrPull` before the app
exists, while Azure checks the pull during creation. The
working order is identity, then the `AcrPull` grant to it, then
the app naming that identity in both `identity` and `registry`.
Day 11's Key Vault grant reuses this same identity.

**Status:** Applied and verified 2026-12-01: registry live with
`smartlead:latest` (Basic, admin disabled); environment
`cae-smartlead` external on snet-infra; app `ca-smartlead`
provisioning Succeeded, revision `ca-smartlead--72w3tb3`
Running and Healthy, 1 replica; URL
ca-smartlead.gentlesky-1de2e824.eastus2.azurecontainerapps.io
(/docs, /openapi.json, /health all HTTP 200); post-apply plan
empty (terraform/plan-day10.log and
terraform/day10-containerapp-show.json in smartlead-on-azure).
Still open: the drill recording.

**Prove it:** running revision URL + `az containerapp show` output
saved in the repo.
**Drill:** "Container Apps, AKS, or ECS: how do you choose?" Answer
from this deployment.

---

## Day 11 — Identity and secrets, the Azure way

**Goal:** no secret in code, in the repo, or in plain environment
configuration. The app's managed identity reads Key Vault.

```hcl
resource "azurerm_key_vault" "main" {
  name                      = "kv-derek-smartlead"
  location                  = azurerm_resource_group.main.location
  resource_group_name       = azurerm_resource_group.main.name
  tenant_id                 = data.azurerm_client_config.current.tenant_id
  sku_name                  = "standard"
  enable_rbac_authorization = true
  purge_protection_enabled  = false   # lab only; say why in the note
}
# The container app's identity gets Secrets User (read only, nothing more)
resource "azurerm_role_assignment" "app_kv" {
  scope                = azurerm_key_vault.main.id
  role_definition_name = "Key Vault Secrets User"
  principal_id         = azurerm_container_app.smartlead.identity[0].principal_id
}
```

Steps: create the vault, move every SmartLead secret into it
(`az keyvault secret set`), rewire the app to read secrets via its
identity at startup, delete the secrets from local config, and grep
the repo to prove none remain
(`git grep -i "password\|secret" -- ':!*.md'`). Then assign one Azure
Policy to the resource group and show it evaluating:

```bash
az policy assignment create -n deny-public-ip --policy "<policy-definition-id>" \
  --scope /subscriptions/<sub>/resourceGroups/rg-smartlead --enforcement-mode Default
az policy state list --resource-group rg-smartlead --query "[?complianceState=='NonCompliant']" -o table
```

**Known gap to settle on the day:** `<policy-definition-id>` and
`<sub>` above are placeholders in the original guide. On Day 11, pick
a real built-in policy (for example the built-in "Deny the creation of
public IP addresses" or an allowed-locations policy), get its real
definition ID with `az policy definition list`, and patch this
section with the verified values the same day.

**Prove it:** a "Secrets handling" note in the repo: what moved, what
the identity can and cannot read, the grep evidence.
**Drill:** "How do you keep secrets out of code in Azure?" Now a
story, not a definition.

**Status:** Applied and verified 2026-12-03: Key Vault
`kv-derek-smartlead` live (Standard, RBAC on, purge protection off
as a lab choice); the app identity holds Key Vault Secrets User,
the operator account Secrets Officer; the webhook secret moved
into the vault and the app rewired to a secret reference, /health
200 on the new revision; Azure Policy `deny-public-ip-on-nic`
(built-in "Network interfaces should not have public IPs")
assigned on rg-smartlead with Deny effect, evaluating with zero
compliance rows because the group holds no network interfaces.
The known-gap placeholders above were settled on the day with the
real policy definition ID. Build and evidence in the
smartlead-on-azure repo (terraform/keyvault.tf). Still open: the
drill recording.

---

## Day 12 — A real data layer: PostgreSQL + Redis

**Goal:** SmartLead off SQLite and onto the data layer the job
descriptions name.

```bash
az postgres flexible-server create -n psql-smartlead -g rg-smartlead -l eastus2 \
  --admin-user smartleadadmin --admin-password "<from-your-password-manager>" \
  --sku-name Standard_B1ms --version 15 --vnet vnet-smartlead --subnet snet-data \
  --private-dns-zone <your-zone-id> --yes
az redis create -n redis-smartlead -g rg-smartlead -l eastus2 --sku Basic --vm-size C0
```

Steps: add a data subnet (`10.30.8.0/24`, delegated to
`Microsoft.DBforPostgreSQL/flexibleServers`) and the private
endpoint/DNS from Day 9's groundwork; run SmartLead's existing Alembic
migrations against PostgreSQL (`alembic upgrade head` with the new
`DATABASE_URL`); set the pool deliberately in the app config and write
down the numbers:

```python
# app/db.py — explicit pool settings, sized for the Day 14 load test
engine = create_async_engine(
    settings.database_url,
    pool_size=10,        # steady connections per replica
    max_overflow=5,      # burst headroom before requests queue
    pool_timeout=30,     # seconds a request waits for a connection before failing
    pool_recycle=1800,   # recycle connections every 30 min
)
```

Add Redis as a cache-aside layer on the app's hottest read path: check
Redis first, on a miss read PostgreSQL and populate with a short TTL.
Record one before/after latency reading for that endpoint.

**Week rule check:** PostgreSQL Flexible Server and Redis are paid;
per the standing rule they are torn down the same day unless the
checkpoint work needs them standing, and any keep-standing decision
gets recorded here with its reason.

**Prove it:** migration output + the before/after cache note in the
repo.
**Drill:** "What happens to a FastAPI service under load when the
database connection pool is too small?" (Requests queue on the pool,
latency climbs, then timeouts; I will see it on Day 14.)

**Status:** Complete 2026-12-07 (built 2026-12-03/04, closed
2026-12-07). PostgreSQL Flexible Server psql-smartlead (Standard_B2s;
the B1ms SKU was refused in eastus2) in snet-data and Azure Managed
Redis redis-smartlead are live. The Alembic migration is at head
c0d1c10f1a86, the app runs on PostgreSQL on revision
ca-smartlead--0000003, and the migration output is filed at
terraform/day12-migration-output.txt in smartlead-on-azure. The road
there was the week's deepest troubleshooting: three faults stacked
behind one symptom (a Key Vault secret that was never a URL, an
Alembic configparser bug on the percent-encoded password, and a
password mismatch), plus a migration job serving its creation-time
secret. All thirteen Day 12 issues are written up in
day-12-postgresql-redis/issues-log.md. Pool settings are explicit in
app/database.py (sync engine: pool_size=10, max_overflow=5,
pool_timeout=30, pool_recycle=1800, pool_pre_ping=True; the guide's
async sketch adapted to the app's sync engine). Redis cache-aside on
GET /api/v1/leads is proven end to end (populate on miss, 60-second
TTL, invalidate on POST, fresh read after a write; proof output at
terraform/day12-step5-verify-output.txt). Latency for
GET /api/v1/leads measured from WSL: before 0.203-0.326s (median
about 0.28s), after 0.168-0.224s (median about 0.19s); over the
public internet the network dominates single requests, so the
cache's real test is the Day 14 load test. Week rule: PostgreSQL
and Redis stay standing past today because the Day 13 pipeline work
and the Day 14 load test build directly on them, and the spend sits
inside the monthly guard budget watch. A watcher (smartlead-watch)
now checks the stack every five minutes and drafts issue entries
automatically. Still open: my drill recording; the non-root image
hardening (issues log #12); a private endpoint for Redis (#11); a
log destination for the environment (Day 12 follow-on).

---

## Day 13 — Pipeline and scale rules

**Goal:** the Veolia pipeline pattern, Azure target; scaling set by
evidence, not defaults.

**First, the Day 12 addendum (decided 2026-12-07): close the Redis
gap.** redis-smartlead still sits on its public endpoint while the
Day 9 architecture puts data services private. Before any pipeline
work: add a private endpoint for Redis in snet-endpoints with its
private DNS zone and VNet link (Terraform; the app's hostname does
not change), verify the private path end to end, then disable
public network access on the cluster, and re-run the Step 5
verifier with public access off as the proof. Check the private
endpoint's standing cost against the guard budget first. The order
matters: the private path is proven before the public one closes.
The cache fails open throughout, so the API is never at risk during
the change. This closes the Day 12 issues log #11. **Completed
2026-12-08:** endpoint live at 10.30.4.4, public access Disabled,
and the full Step 5 sequence re-verified with public access off
(terraform/day13-redis-private-verify-output.txt in
smartlead-on-azure). The re-run caught the cluster-client finding
(issues log #14): through the private endpoint the cluster announces
its real topology, so the app now uses the Redis cluster client.
Issues #15 and #16 record the day's tooling lessons.

`.github/workflows/deploy.yml`:

```yaml
name: deploy-smartlead
on:
  push: { branches: [main] }
permissions: { id-token: write, contents: read }
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: azure/login@v2
        with:
          client-id: ${{ secrets.AZURE_CLIENT_ID }}
          tenant-id: ${{ secrets.AZURE_TENANT_ID }}
          subscription-id: ${{ secrets.AZURE_SUBSCRIPTION_ID }}
      - name: Build and push
        run: |
          az acr build --registry acrdereksmartlead --image smartlead:${{ github.sha }} .
      - name: Deploy new revision
        uses: azure/container-apps-deploy-action@v1
        with:
          containerAppName: ca-smartlead
          resourceGroup: rg-smartlead
          imageToDeploy: acrdereksmartlead.azurecr.io/smartlead:${{ github.sha }}
```

Federated (OIDC) login, no stored Azure password: that is the point
of the `azure/login` setup. Then add scale rules to the Terraform
template block:

```hcl
http_scale_rule {
  name                = "http-concurrency"
  concurrent_requests = 50        # new replica per 50 concurrent requests
}
```

Keep min replicas 1, max 3 until Day 14 gives real numbers.

**Prove it:** a green pipeline run + the scale rules in Terraform.
**Drill:** "Tell me about a time you scaled a system." I finish
building the honest project version of this answer on Day 14.

**Status:** Not started.

---

## Day 14 — Load test, break it, Week 2 checkpoint

**Goal:** evidence. What breaks first, what one change fixes, what the
numbers do.

`loadtest/locustfile.py`:

```python
from locust import HttpUser, task, between

class LeadUser(HttpUser):
    wait_time = between(0.5, 2)
    @task(3)
    def list_leads(self):
        self.client.get("/api/leads")
    @task(1)
    def create_lead(self):
        self.client.post("/api/leads", json={"name": "Load Test", "email": "load@example.com", "source": "locust"})
```

```bash
pip install locust
locust -f loadtest/locustfile.py --host https://<your-container-app-url> --headless -u 50 -r 5 -t 5m --csv loadtest/run1
# Watch in parallel: az containerapp replica list, Azure Monitor metrics, DB connections
```

Steps: ramp 10, 50, 100 users; record where it degrades (app CPU,
pool exhaustion, Redis hit rate, cold starts). Change exactly one
thing (pool size, scale threshold, or cache coverage), rerun, record
the difference.

**Prove it (Week 2 checkpoint):** the repo holds the Terraform module
with remote state, the network diagram, the secrets note, the
pipeline, and **Scaling Write-Up v1**: what broke, what I changed,
what the numbers did, in my own words.
**Drill:** deliver the scaling story out loud in two minutes. Record
it.

**Status:** Not started.
