# Day 13 issues log

## Issue 1: GitHub's OIDC subject no longer matches the textbook format

**Symptom.** The pipeline's first run failed at the azure/login step
in 17 seconds: AADSTS700213, no matching federated identity record
found for the presented assertion subject. Nothing was built or
deployed; ACR showed no new image and the app no new revision.

**Detection.** The failed run in GitHub Actions, with the exact error
read from the step log; the empty registry and unchanged revision
confirmed the run died before the build step.

**Troubleshooting.** Compared the two subject strings side by side.
Configured on the federated credential:
repo:dowusubekoe-dev/crewsite-smartlead:ref:refs/heads/main.
Presented by GitHub in the assertion:
repo:dowusubekoe-dev@53391732/crewsite-smartlead@1422373126:ref:refs/heads/main.
Issuer and audience matched; only the subject differed.

**Root cause.** GitHub now presents the OIDC subject in an ID-based
form, with the owner and repository numeric IDs embedded, so a
renamed or transferred repository cannot silently inherit trust.
The federated credential was created with the documented name-based
subject, which no longer matches what GitHub asserts.

**Resolution.** Deleted and recreated the federated credential with
the exact subject from the error message, and re-ran the workflow
from the Actions page (21:20 EST, 2026-12-08).

**Prevention.** When an OIDC login fails with AADSTS700213, copy the
subject from the error itself, not from documentation: the presented
assertion is the ground truth. A repo rename or transfer means
re-checking this subject before the next deploy.

**Status.** Fix applied 2026-12-08; re-run result recorded in
notes.md.
STAR: yes
