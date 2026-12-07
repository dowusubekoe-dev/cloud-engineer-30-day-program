## Day 9 - Network first (2026-11-30)

- Resource-group handling: IMPORT. rg-smartlead was created with
  the az CLI on Day 8; Day 9 opened by adding the
  azurerm_resource_group.main block and importing the group, so
  Terraform manages it and no plan tries to recreate it.
- Applied from terraform/network.tf: vnet-smartlead
  (10.30.0.0/16, East US 2); snet-infra 10.30.0.0/23 delegated to
  Microsoft.App/environments; snet-endpoints 10.30.4.0/24. The
  10.30 design was settled on 2026-11-29; the filed 10.0.0.0/16
  four-/24 design cannot host a Container Apps environment (the
  delegated subnet needs /23 or larger).
- NSGs: nsg-infra (no custom rules; Microsoft guidance is not to
  restrict the delegated Container Apps subnet, Azure defaults
  govern) and nsg-endpoints with one custom inbound rule,
  deny-internet-inbound (priority 100, source Internet, Deny).
  Both associated to their subnets; verified in the portal and
  by az CLI.
- Private DNS zone privatelink.postgres.database.azure.com
  created and linked to the VNet (link-vnet-smartlead, Completed,
  auto-registration disabled). The private endpoint itself is
  Day 12; the DNS records arrive with it.
- Verified after apply: terraform plan returns "No changes. Your
  infrastructure matches the configuration." Saved as
  terraform/plan-day9.log. Screenshots: see screenshots.md,
  Day 9 section. Cost: VNet, NSGs, and the DNS zone are
  effectively free; nothing paid appeared in any plan.
- Guide gaps found and patched the same day in both copies of
  week2-README.md: the Day 9 section still carried the stale
  "reconcile before building" CIDR warning after the 2026-11-29
  decision, and its sketch wrote the service_delegation block as
  a one-liner with two arguments, which is invalid HCL. Both are
  fixed.
- Still open after Day 9: the internal vs external Container Apps
  environment decision and its trade-off note for the repo README
  (Day 9 task in the guide, not yet decided); the repo
  architecture diagram still shows the superseded 10.0 design and
  needs its redraw to 10.30; the Day 9 drill recording (script
  ready in the Day 9 prep package; recording is mine to make).
