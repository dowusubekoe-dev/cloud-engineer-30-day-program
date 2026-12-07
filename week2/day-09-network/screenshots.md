# Day 9 screenshots - Azure portal evidence

Captured 2026-11-30 in my Chrome during the Day 9 session. The
browser tooling could not export the PNGs directly; the files were
recovered from the browser session's own snapshot frames and saved
here as PNGs. The subscription ID and the signed-in account block
in the portal header are masked in these committed copies (public
repo); the names, statuses, and figures that carry the evidence
stay readable.

1. day9-00-resource-group.png - rg-smartlead overview after the
   core apply: the Private DNS zone, the tfstate storage account,
   and vnet-smartlead (the two NSGs were added minutes later).
2. day9-01-vnet-overview.png - vnet-smartlead Overview: Address
   space 10.30.0.0/16, Location East US 2, Subnets: 2 subnets.
3. day9-02-subnets.png - Subnets list after the NSG apply:
   snet-infra 10.30.0.0/23, 507 available IPs, delegated to
   Microsoft.App/environments, security group nsg-infra;
   snet-endpoints 10.30.4.0/24, 251 available IPs, no delegation,
   security group nsg-endpoints.
4. day9-03-nsg-endpoints.png - nsg-endpoints Inbound security
   rules: the one custom rule, deny-internet-inbound (priority
   100, source Internet, Deny), above the default rules
   (AllowVnetInBound 65000, AllowAzureLoadBalancerInBound 65001,
   DenyAllInBound 65500).
5. day9-04-dns-zone-link.png - Private DNS zone
   privatelink.postgres.database.azure.com, Virtual Network Links:
   link-vnet-smartlead, Link Status Completed, Virtual Network
   vnet-smartlead, Auto-Registration Disabled.
6. Terminal evidence - terraform plan after apply is saved as
   text instead of a PNG, the Day 8 precedent:
   terraform/plan-day9.log holds the post-apply plan output,
   "No changes. Your infrastructure matches the configuration."
