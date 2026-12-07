# Day 11 command log - Identity and secrets (2026-12-03)

Key Vault and the policy assignment applied from
smartlead-on-azure/terraform (keyvault.tf, policy.tf):

```bash
terraform plan
terraform apply
terraform plan     # post-apply check: "No changes" (plan-day11.log)
```

Verification reads (outputs saved beside the Terraform in
smartlead-on-azure/terraform/ as day11-*.json):

```bash
az keyvault show -n kv-derek-smartlead -g rg-smartlead
az containerapp show -n ca-smartlead -g rg-smartlead
```

Facts those reads established: the vault is RBAC-enabled (access
policies empty), and the app's user-assigned identity (id-smartlead)
holds the "Key Vault Secrets User" role on the vault. The app consumes
its secrets as Key Vault references through that identity; no secret
value exists in code, in the image, or in Terraform state beyond the
references themselves. One Azure Policy assignment was made and
recorded (day11-policy-assignment.json); the compliance view showing
zero rows is expected, because rg-smartlead contains zero network
interfaces for the policy to evaluate.
