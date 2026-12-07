# Day 6 issues log

Format per issue: symptom, how it was troubleshooted, root cause,
resolution (with the commands or scripts used), and status.

## Issue 1: First VPC delete failed - DependencyViolation

**Symptom.** During the Path B teardown, deleting the hand-built VPC
(vpc-0318b57b8c085ac94) failed with DependencyViolation.

**Troubleshooting.** Worked the dependency list from the teardown
record (teardown.log): ASG, launch template, ALB, listener, target
group, security groups, subnets, route tables, and IGW were all
already deleted. The remaining attachment was the S3 gateway VPC
endpoint (vpce-0865d395b0fc01d99) from the Day 2 design - easy to miss
because gateway endpoints live on route tables, not in the subnet list.

**Resolution.** Deleted the endpoint, retried the VPC delete, and
verified it: InvalidVpcID.NotFound for vpc-0318b57b8c085ac94.

**Status.** Resolved.

## Issue 2: Lock table "already exists" on bootstrap

**Symptom.** Creating the DynamoDB lock table returned
ResourceInUseException.

**Troubleshooting.** Instead of treating it as a failure, verified the
existing table: derek-lab-tflock was ACTIVE, PAY_PER_REQUEST, with the
LockID HASH key - exactly the desired state.

**Resolution.** None needed; the bootstrap script's check-first design
absorbed it. The state bucket (derek-lab-tfstate) was created fresh
and verified: versioning on, AES256 default encryption, Block Public
Access all on.

**Status.** Resolved (verified, not an error).

## Issue 3: Terraform runs depended on shell environment

**Symptom.** Derek's original main.tf set no `profile` in the provider
or backend blocks, so every run silently depended on shell env vars
being right in that terminal.

**Resolution.** Pinned `profile = "terraform"` in both blocks so the
project runs the same from any shell. The original file is preserved
beside it as main.tf.derek-orig.

**Status.** Resolved.

## Issue 4: Cost - the rebuilt stack outruns the budget

**Symptom.** The full stack runs about $75-80/month (NAT gateway about
$32 of it) against a $10/month budget guard.

**Resolution.** Derek's call on the day: destroy the same evening
(39 destroyed, state empty, snapshot app-db-manual-1 preserved, zero
EIPs held) and re-apply on Day 7, which takes about 7 minutes. Two
idle Elastic IPs found billing pennies during the run were released
as teardown hygiene.

**Status.** Resolved by decision; the apply/destroy rhythm is the
standing pattern for this stack.
