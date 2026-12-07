# Day 8 issues log

Format per issue: symptom, how it was troubleshooted, root cause,
resolution (with the commands or scripts used), and status.

## Issue 1: Cohort-era ARM_* variables silently steering Terraform auth

**Symptom.** WSL's ~/.bashrc exported ARM_CLIENT_ID, ARM_CLIENT_SECRET
(a service principal secret), ARM_SUBSCRIPTION_ID, and ARM_TENANT_ID
from an earlier cohort setup. Any azurerm run in a fresh shell would
authenticate as that service principal against that subscription,
regardless of the az CLI login - a wrong-account accident waiting to
happen.

**Troubleshooting.** Compared the environment the shell presented
against the account the az CLI reported (`az account show`). The
mismatch was in the exports, not in Azure.

**Root cause.** Leftover environment configuration outliving the
project it belonged to.

**Resolution.** The whole ARM_* block is commented out in ~/.bashrc
with a dated note (backup ~/.bashrc.bak-2026-11-27-armfix). Already
open terminals clear it with:

```bash
unset ARM_CLIENT_ID ARM_CLIENT_SECRET ARM_SUBSCRIPTION_ID ARM_TENANT_ID
```

The secret's value was never printed or recorded anywhere.

**Status.** Resolved.

## Issue 2: Several subscriptions on one sign-in

**Symptom.** The sign-in shows more subscriptions than the one this
program builds in; picking by position or default would have put
resources in the wrong place.

**Troubleshooting.** `az account list` reviewed against the program's
record; only "Azure Subscription 1" (id prefix c6172d8a) is Derek's to
build in. Program docs cite only the 8-character prefix.

**Resolution.** All Day 8+ commands pin that subscription explicitly.

**Status.** Resolved.

## Issue 3: Portal screenshots could not be exported

**Symptom.** Same tooling limit as Week 1: the browser worker can view
portal pages but cannot export PNG files.

**Resolution.** The harness snapshot-frame method (proven on Week 1's
recapture): frames saved on disk were converted to PNG, subscription
and account IDs blurred, and the five Day 8 shots committed to
smartlead-on-azure/screenshots/.

**Status.** Resolved.
