# Day 5 issues log

Format per issue: symptom, how it was troubleshooted, root cause,
resolution (with the commands or scripts used), and status.

## Issue 1: World-open SSH security group (deliberate test, remediated)

**Symptom.** Security group w1-bad-sg (sg-02873315ed049e15b) allowed
inbound SSH (22) from 0.0.0.0/0. It was created deliberately on Day 5
as a controlled test of the detection loop, attached to no network
interfaces, alongside a throwaway bucket
(derek-lab-bad-public-428101261622).

**Troubleshooting / detection.** AWS Config rule
restricted-common-ports evaluated the group NON_COMPLIANT; Security
Hub reflected the same evaluation. CloudTrail Event History traced
creation to a CreateSecurityGroup event on 2026-11-19 05:25:33 ET,
principal derek-admin (event ID 3fd67e91-0359-4b19-9362-747305b0375a),
confirming the deliberate lab action, not an unknown actor. The full
incident write-up is finding-note.md in this folder.

**Resolution.** Deleted the security group in the console on
2026-11-23 (attached to nothing; had it been attached, the rule would
have been replaced in place, not the group deleted). Deleted the
throwaway bucket in the same session; its Block Public Access had
held throughout (Config: COMPLIANT on s3-bucket-public-read-prohibited).

**Status.** Resolved.

## Issue 2: Real pre-existing exposure found by the same rule

**Symptom.** restricted-common-ports also flagged
ad-groceries-backend-sg (sg-0aa1f7eab3ba43412), world-open on ports
22, 80, 443, and 3001. This group is not part of the lab build; it
predates it and is attached to nothing.

**Troubleshooting.** Verified from the Config evaluation and the
group's attachments: attached to no ENIs, so the exposure is latent
(nothing is reachable through it today), but the rules are live and
would expose the first instance that ever attaches.

**Resolution.** None applied. Recorded as a follow-up; revoking the
port 22 rule (the minimum fix) still needs Derek's go-ahead.

**Status.** OPEN - awaiting Derek's decision.

## Issue 3: Inspector coverage gap - instances it cannot see

**Symptom.** ec2-instance-managed-by-systems-manager returned no
results and Inspector coverage was 0 of 2: both ASG instances were
SSM-unmanaged, so Inspector had nothing to scan.

**Troubleshooting.** Checked the Config rule results against the
instances' SSM status; the gap is agent coverage, not an Inspector
fault.

**Resolution.** Recorded honestly as a coverage gap and follow-up in
the day's notes rather than counted as a pass.

**Status.** OPEN - follow-up (SSM-manage the instances or accept the gap).

## Issue 4: No MFA on the lab IAM users

**Symptom.** None of the three lab IAM users (derek-admin,
cloud-eng-iac, terraform) had MFA enrolled, a standing Day 5 finding.

**Status.** OPEN - Derek to enroll.

## Issue 5: CloudTrail Trails list empty in the management account

**Symptom.** The management account's CloudTrail Trails list is empty
even though Event History works and was used successfully in Issue 1.

**Status.** OPEN - question recorded; Event History covers the lab's
needs, so it never blocked the work.

## Reviewed and closed as by-design

ctf_sg (sg-0b528f2c93f9fad9d) was also NON_COMPLIANT on
restricted-common-ports (22, 80, 8080, 8083). Reviewed: those ports
are open by design for CTF work. Left untouched, deliberately.
