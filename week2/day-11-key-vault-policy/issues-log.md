# Day 11 issues log

Format per issue: symptom, how it was troubleshooted, root cause,
resolution (with the commands or scripts used), and status.

## Issue 1: The policy compliance view showed zero rows

**Symptom.** After the Day 11 Azure Policy assignment, the compliance
view showed no data at all, which reads like the policy is not
evaluating anything.

**Troubleshooting.** Checked what the assigned policy actually
evaluates (network interfaces) against what rg-smartlead contains:
zero network interfaces. A Container Apps environment's networking is
platform-managed and does not surface as NICs in the resource group.

**Root cause.** Nothing to evaluate, not a broken assignment - the
assignment itself verified live (terraform/day11-policy-assignment.json).

**Resolution.** None needed; the explanation is recorded in the day's
notes so the empty view is never mistaken for a failure again. The
vault side of the day verified cleanly in the same pass: RBAC-enabled,
access policies empty, and id-smartlead holding Key Vault Secrets
User (terraform/day11-keyvault-show.json).

**Status.** Resolved (explained). No other issues are in Day 11's record.
