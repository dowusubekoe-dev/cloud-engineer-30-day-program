# Day 10 command log - SmartLead onto Container Apps (2026-12-01)

Image built and pushed by ACR Tasks (no local Docker push):

```bash
az acr build --registry acrdereksmartlead --image smartlead:latest .
```

First apply failed on image pull (UNAUTHORIZED): the app had no
`registry` block and its system-assigned identity raced the AcrPull
grant. The fix, applied to terraform/app.tf: a user-assigned identity
(id-smartlead) referenced by the app's registry block, with the AcrPull
role assignment ordered before the app. Then:

```bash
terraform apply    # cae-smartlead + ca-smartlead created
terraform plan     # post-apply check
```

Result: revision Healthy, 1 replica, app answering on its public FQDN
(ca-smartlead.gentlesky-1de2e824.eastus2.azurecontainerapps.io):

```bash
curl -s -o /dev/null -w "%{http_code}" https://ca-smartlead.gentlesky-1de2e824.eastus2.azurecontainerapps.io/health   # 200
curl -s -o /dev/null -w "%{http_code}" https://ca-smartlead.gentlesky-1de2e824.eastus2.azurecontainerapps.io/docs     # 200
```

One trap found and fixed the same day: the post-apply plan wanted to
replace the environment and app over `infrastructure_resource_group_name`,
a value Azure sets itself (ForceNew in azurerm 3.117). Resolved
non-destructively with a lifecycle ignore_changes on the environment
plus a pinned workload_profile_name on the app. Final plan: "No changes"
(saved as terraform/plan-day10.log in smartlead-on-azure).
