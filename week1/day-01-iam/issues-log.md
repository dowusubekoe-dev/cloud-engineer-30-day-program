# Day 1 issues log

Format per issue: symptom, how it was troubleshooted, root cause,
resolution (with the commands or scripts used), and status.

## Issue 1: The guide referenced files it never supplied

**Symptom.** The Day 1 tasks pointed at budget and policy files
(permission boundary, SCP deny list) whose contents were never given,
the same gap Day 3's notes later flagged for its JSON files.

**Troubleshooting.** Checked the guide end to end for the missing
contents; they were not there. Treated the files as deliverables to
author rather than inputs to find.

**Root cause.** Guide authoring gap, not an account problem.

**Resolution.** Authored the templates in this folder:
`permission-boundary-template.json` (per-principal ceiling) and
`scp-deny-template.json` (organization-wide deny list: CloudTrail
tampering, disabling Config/GuardDuty/Security Hub, disabling
encryption, leaving the organization), and created the `monthly-guard`
budget ($10/month, alert at 80%). The decisions the templates still
need are listed as prompts in notes.md.

**Status.** Resolved. No other operational issues are in Day 1's record.
