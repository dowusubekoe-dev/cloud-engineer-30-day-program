# Day 3 issues log

Format per issue: symptom, how it was troubleshooted, root cause,
resolution (with the commands or scripts used), and status.

## Issue 1: Guide gaps - missing JSON contents and placeholder commands

**Symptom.** The guide referenced `ec2-trust.json`, `lt-data.json`, and
`tt.json` without giving their contents, gave the ASG command with
placeholders (`<app-subnet-1>`, `<tg-arn>`), and included no commands
at all for the target group, ALB, or listener.

**Troubleshooting.** Inventoried every file and command the day's steps
assumed, and confirmed each gap against the guide text before writing
anything.

**Root cause.** Guide authoring gaps (same pattern as Day 1).

**Resolution.** Authored the three JSON files in this folder and wrote
`day3-alb-asg.sh`, which carries the full sequence (target group, ALB,
listener, ASG) with the real subnet IDs filled in. Role, launch
template, ALB, and ASG then re-ran cleanly.

**Status.** Resolved.

## Issue 2: Hidden dependency on Day 2

**Symptom.** Day 3's ALB/ASG step needs Day 2's security groups; run
out of order, the app security group does not exist yet.

**Resolution.** Ordering documented in notes.md:
`week1/day-02-network/day2-part2.sh` runs first.

**Status.** Resolved (documented).

## Issue 3: HTTP-only lab vs the 443 design (accepted simplification)

**What.** Day 2's SG design is 443-based, the production pattern. The
lab has no domain or TLS certificate, so the ALB listens on HTTP 80
and matching port-80 rules were added beside the 443 rules.

**Resolution.** Accepted for the lab and documented honestly in
notes.md, including the production path (ACM certificate, 443
listener, 80-to-443 redirect, port-80 rules removed). Not a defect to
hide; a stated trade-off.

**Status.** Accepted, documented.
