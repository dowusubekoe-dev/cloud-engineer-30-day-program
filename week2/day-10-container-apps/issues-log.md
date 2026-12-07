# Day 10 issues log

Format per issue: symptom, how it was troubleshooted, root cause,
resolution (with the commands or scripts used), and status.

## Issue 1: First apply failed - image pull UNAUTHORIZED

**Symptom.** `terraform apply` created the environment but the app
could not pull its image from acrdereksmartlead: UNAUTHORIZED.

**Troubleshooting.** Read the revision's pull failure against app.tf.
Two defects compounded: the container app had no `registry` block
telling it which identity to pull with, and it relied on its
system-assigned identity, which does not exist until the app does -
so the AcrPull grant raced the app's creation.

**Root cause.** Identity ordering: the grant cannot precede the
identity, and the app cannot pull before the grant.

**Resolution.** Restructured app.tf around a user-assigned identity
(id-smartlead) that Terraform creates first: identity, then the
AcrPull role assignment against its principal, then the app with a
`registry { server, identity }` block referencing it. Fix scripts:
fix-app-tf-uai.py and fix-app-tf-blocks.py. Second apply landed:
ca-smartlead Succeeded, revision Healthy, app answering 200 on
/health, /docs, and /openapi.json.

**Status.** Resolved.

## Issue 2: Post-apply plan wanted to replace the environment and app

**Symptom.** With everything live and healthy, `terraform plan`
proposed destroying and recreating the environment and the app -
over `infrastructure_resource_group_name`, a value Azure sets itself
(ME_cae-smartlead_rg-smartlead_eastus2) that the azurerm 3.117
provider marks ForceNew.

**Troubleshooting.** Diffed the plan attribute by attribute; the only
forcing change was that Azure-managed name, not any real drift.

**Resolution.** Non-destructive: a lifecycle
`ignore_changes = [infrastructure_resource_group_name]` block with an
explanatory comment on the environment, and
`workload_profile_name = "Consumption"` pinned on the app. Fix
scripts: fix-app-tf-ignorechanges.py, fix-app-tf-infrarg.py,
fix-app-tf-workloadprofile.py. Result: empty plan, saved as
terraform/plan-day10.log.

**Status.** Resolved.

## Issue 3: A routed session proposed managing the Terraform state store

**Symptom.** A CLI session offered a modification menu whose first
option was bringing stderektfstate - the storage account holding this
configuration's own Terraform state - under this configuration's
management.

**Troubleshooting.** Traced what the state store holds: this config's
own state blob. Managing the store from the configuration whose state
it holds is circular; a bad apply could strand or destroy the state
itself.

**Resolution.** Option rejected outright. The rest of the menu was
adjudicated the same way: private ingress contradicts the settled
external design; multi-revision mode is premature; health probes and
pinning the image tag are legitimate and deferred to Days 13/14.

**Status.** Resolved (no change made).
