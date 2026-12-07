# Day 7 issues log

Format per issue: symptom, how it was troubleshooted, root cause,
resolution (with the commands or scripts used), and status.

## Issue 1: The Day 5 Security Hub baseline was not comparable

**Symptom.** Day 7's scores (overall 76%, Foundational 80%, computed
from active findings) looked like a leap from Day 5's console numbers
(overall 8%, CIS 6%) - too big to credit to remediation alone.

**Troubleshooting.** Compared like with like. Day 5's snapshot was
taken minutes after the Foundational standard finished enabling, when
most controls had never evaluated (11 passed / 47 failed of 58 seen).
Day 7 counted 390 controls evaluated. Separately, CIS AWS Foundations
v1.2.0 cannot be scored from the CLI at all: its control IDs are
legacy (CIS.x.y) and do not join to finding GeneratorIds, so the
console is the only CIS source.

**Root cause.** An evaluation-timing artifact in the baseline, plus a
measurement-method limit - not a scoring error on either day.

**Resolution.** The honest comparison is written into the Day 7 notes:
today's numbers are partly wider evaluation and partly real (the Day 5
remediation and the clean Terraform rebuild removed the lab's own
failures). The remaining 94 failed controls are mostly account hygiene
outside the lab stack (ECR lifecycle and tag immutability, S3 logging
and lifecycle, DynamoDB point-in-time recovery, EBS encryption,
default security groups).

**Status.** Resolved (methodology recorded).

## Issue 2: No console screenshots could be captured (Days 5-7)

**Symptom.** The browser tooling could display console pages but
could not save PNG files, so Days 5, 6, and 7 have no portal
screenshots; their evidence is notes, logs, and CLI output.

**Resolution.** Solved the next day (2026-11-26) outside the browser:
the harness saves each step's frame on disk, and those frames were
converted to landscape PNGs with the account ID masked. All Day 1-7
screenshots were recaptured that way - except three originals kept
deliberately, where a recapture would have hidden a real Terraform
parity gap.

**Status.** Resolved (2026-11-26).

## Issue 3: November spend over the $10 budget guard

**Symptom.** Cost Explorer at the Day 7 pass: $16.37 month to date
against the $10 monthly-guard budget, forecast $19.73.

**Troubleshooting.** Top five by cost: Elastic Load Balancing $4.61,
EC2-Other $3.38, AWS Config $3.26, VPC (NAT) $1.81, EC2 Compute $1.63.
GuardDuty, Security Hub, and Inspector were still inside the 30-day
free trials started 2026-11-17 (expiry check scheduled 2026-12-14),
so the security layer's standing cost is Config, not the detectors.

**Resolution.** The checkpoint stack was destroyed at the end of Day 7
(39 destroyed, state verified at 0) and the standing items kept are
the cheap ones on purpose: the snapshot, the tfstate bucket and lock
table, and the Day 5 security services.

**Status.** Resolved.
