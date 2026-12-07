# Day 9 command log - Network first (2026-11-30)

The approved design (10.30 sketch, approved 2026-11-29) applied from
smartlead-on-azure/terraform/network.tf:

```bash
terraform plan     # review: VNet, 2 subnets, 2 NSGs, private DNS zone + link
terraform apply
terraform plan     # post-apply check
```

Result: apply landed the VNet (10.30.0.0/16), snet-infra (10.30.0.0/23,
delegated to Microsoft.App/environments), snet-endpoints (10.30.4.0/24),
nsg-infra (no custom rules), and nsg-endpoints (deny-internet-inbound,
priority 100), plus the PostgreSQL private DNS zone and its VNet link.
The post-apply plan reported "No changes" (saved as
terraform/plan-day9.log in smartlead-on-azure).

Live state cross-checked with the Azure CLI:

```bash
az network vnet show -g rg-smartlead -n vnet-smartlead \
  --query "{addressSpace:addressSpace.addressPrefixes, subnets:subnets[].{name:name, prefix:addressPrefix}}"
```
