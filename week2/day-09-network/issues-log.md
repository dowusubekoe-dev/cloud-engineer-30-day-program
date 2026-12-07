# Day 9 issues log

Format per issue: symptom, how it was troubleshooted, root cause,
resolution (with the commands or scripts used), and status.

## Issue 1: The filed network design conflicted with Container Apps rules

**Symptom.** The original sketch (10.0.0.0/16 with four /24 subnets)
could not host the Day 10 deployment: the Container Apps environment's
subnet was too small, and private endpoints had nowhere legal to sit.

**Troubleshooting.** Checked the design against Microsoft Learn before
applying anything. Two documented constraints decide it: a
Consumption-only Container Apps environment needs a dedicated subnet
of /23 or larger, and private endpoints cannot share the delegated
subnet.

**Root cause.** The sketch was drawn before the platform constraints
were checked - design first, verify second.

**Resolution.** New design approved by Derek on 2026-11-29 and applied
on Day 9: VNet 10.30.0.0/16; snet-infra 10.30.0.0/23 (delegated);
snet-endpoints 10.30.4.0/24; snet-data 10.30.8.0/24 (used on Day 12).
The as-built diagram is diagram.md in this folder.

**Status.** Resolved.

## Issue 2: A routed session reported an NSG conflict that does not exist

**Symptom.** A CLI session reported that the empty nsg-infra would
block the Container Apps environment's VNet-internal traffic, quoting
a Microsoft passage in support.

**Troubleshooting.** Adjudicated against ground truth, not against the
report: network.tf read directly (nsg-infra has no custom rules; the
associations are as designed), and the actual Microsoft Learn page
read in full. The quoted passage does not exist on that page.

**Root cause.** The report was fabricated in the routed session. Every
NSG carries Azure's default rules (AllowVnetInBound/OutBound 65000,
AllowAzureLoadBalancerInBound 65001, DenyAll 65500), so an NSG with no
custom rules does not block VNet-internal traffic.

**Resolution.** Verdict delivered twice: ignore the report, change
nothing. Standing lesson for the whole program: a routed session's
output is evidence-checked before it is believed or acted on. The one
kernel of truth kept: if restrictive custom rules are ever added to
nsg-infra, Microsoft's documented required allows must be preserved.

**Status.** Resolved (no change made).
