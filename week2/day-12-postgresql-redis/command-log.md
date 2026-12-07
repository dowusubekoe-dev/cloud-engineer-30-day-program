# Day 12 command log - migration diagnosis and fix (2026-12-07)

Diagnosis (read-only; secret values were only ever held in shell
variables and checked by shape - length and pattern - never printed):

```bash
az containerapp job execution list -n job-smartlead-migrate -g rg-smartlead
az containerapp revision list -n ca-smartlead -g rg-smartlead
az keyvault secret show --vault-name kv-derek-smartlead -n database-url   # shape checks only
```

Credential correction (run by Derek; the password itself is in his
password manager and appears nowhere in this repo):

```bash
az postgres flexible-server update -g rg-smartlead -n psql-smartlead --admin-password "<NEW-PASSWORD>"
az keyvault secret set --vault-name kv-derek-smartlead --name database-url --value "postgresql://smartleadadmin:<NEW-PASSWORD>@psql-smartlead.postgres.database.azure.com:5432/smartlead?sslmode=require"
```

Migration job repair (the recreated job binds the current secret;
the PostgreSQL "1 changed" is Terraform catching up to the password
reset above):

```bash
terraform plan  -replace="azurerm_container_app_job.migrate" -var "postgres_admin_password=<NEW-PASSWORD>"
terraform apply -replace="azurerm_container_app_job.migrate" -var "postgres_admin_password=<NEW-PASSWORD>"
# Apply complete: 1 added, 1 changed, 1 destroyed

az containerapp job start -n job-smartlead-migrate -g rg-smartlead
az containerapp job execution list -n job-smartlead-migrate -g rg-smartlead
# job-smartlead-migrate-gaza96y: Succeeded (no-op run, migration already at head)
```

App roll and end-to-end proof:

```bash
az containerapp update -n ca-smartlead -g rg-smartlead --revision-suffix dec07
# ca-smartlead--dec07: Running, Healthy, 100% traffic
# ca-smartlead--0000002 (crash-looping, 828 restarts): deprovisioned

curl -s https://ca-smartlead.gentlesky-1de2e824.eastus2.azurecontainerapps.io/health        # 200
curl -s -X POST https://ca-smartlead.gentlesky-1de2e824.eastus2.azurecontainerapps.io/api/v1/leads \
  -H "Content-Type: application/json" \
  -d '{"name":"Day 12 Proof Test","email":"day12-proof@example.com","source":"day12-verification"}'   # 201
curl -s https://ca-smartlead.gentlesky-1de2e824.eastus2.azurecontainerapps.io/api/v1/leads  # the test lead, from PostgreSQL
```

Baseline latency for the Step 5 cache comparison, five reads of
GET /api/v1/leads from WSL before any caching: 0.279s, 0.326s, 0.300s,
0.255s, 0.203s (median about 0.28s).

Tests after the Step 4 pool change (project virtualenv - the system
python does not carry the project dependencies):

```bash
.venv/bin/python -m pytest -q   # 13 passed
```
