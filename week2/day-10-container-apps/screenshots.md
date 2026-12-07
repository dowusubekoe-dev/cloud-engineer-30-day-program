# Day 10 screenshots - Azure portal evidence

Captured 2026-12-01 in my Chrome during the Day 10 close-out,
landscape, 1656 x 1080 px. As on Day 8, the files were recovered
from the browser session's own snapshot frames and saved here as
PNGs. The subscription ID and the signed-in account block in the
portal header are masked in these committed copies (public
repo); the names, statuses, and figures that carry the evidence
stay readable.

1. day10-00-container-app.png - Container App ca-smartlead,
   Overview: Status Running, Application Url
   ca-smartlead.gentlesky-1de2e824.eastus2.azurecontainerapps.io,
   Container Apps Environment cae-smartlead, Location East US 2,
   Environment type Workload profiles.
2. day10-01-revisions.png - ca-smartlead, Revisions and
   replicas: the one revision ca-smartlead--72w3tb3, created
   12/1/2026 7:09:38 AM, Running status, Traffic 100,
   Replicas 1.
3. day10-02-acr-repository.png - Container registry
   acrdereksmartlead, Repositories: repository smartlead,
   Tag count 1, Manifest count 1, tag latest, last modified
   12/1/2026 5:45 AM EST.
4. day10-03-environment.png - Container Apps Environment
   cae-smartlead, Overview: Status Succeeded, Virtual network
   vnet-smartlead, Infrastructure subnet snet-infra, Static IP
   20.96.70.96, Applications 1 (ca-smartlead).
5. Terminal evidence - terraform plan after apply is saved as
   text instead of a PNG, the Day 8/9 precedent:
   terraform/plan-day10.log holds the post-apply plan output,
   "No changes. Your infrastructure matches the configuration."
   The full az containerapp show output is saved beside it as
   terraform/day10-containerapp-show.json.
