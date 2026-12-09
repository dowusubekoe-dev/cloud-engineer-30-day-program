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

## Issue 2: AcrPush alone cannot run a cloud build

**Symptom.** Attempts 2 and 3 of the first pipeline run failed at
the Build and push step. Attempt 2: the registry "could not be
found" in the subscription. Attempt 3 (after Reader was added): the
registry was found and the source packed, but the run failed with
AuthorizationFailed on the action
Microsoft.ContainerRegistry/registries/listBuildSourceUploadUrl/action.

**Detection.** The failed runs' step logs, read in full after each
attempt; each attempt's error named exactly the next missing piece.

**Troubleshooting.** Read the AcrPush role definition itself: it
grants only registries/pull/read and registries/push/write. It has
no registries/read, so the CLI cannot resolve the registry (and
Azure reports an unreadable resource as not found). It also has
none of the ACR Tasks actions a cloud build needs: getting the
upload URL for the build context is only the first of them
(scheduleRun and friends follow).

**Root cause.** AcrPush is designed for pushing from a local Docker
daemon. az acr build is a control-plane operation: resolve the
registry, upload the context, schedule a run, stream its logs.
The role set was chosen from the role's name instead of its
definition.

**Resolution.** Scoped to the single registry resource, the
pipeline identity now holds AcrPush, Reader, and Contributor (the
documented requirement for ACR Tasks). Attempt 4 succeeded end to
end: image tagged fc73ffc (the commit SHA) in ACR, revision
ca-smartlead--0000004 Healthy at 100% traffic, app answering 200.

**Prevention.** Read a role's definition before assigning it; the
name is marketing, the actions list is the truth. A tighter custom
role carrying exactly the build actions is the recorded refinement
if this identity is ever hardened further; Contributor stays
scoped to the one registry, never the resource group.

**Status.** Resolved 2026-12-08.
STAR: yes

## Issue 3: SmartLead CI red on every commit since Nov 26 (pre-existing, diagnosed tonight)

**Symptom.** The SmartLead CI workflow failed on every commit from
Nov 26 onward (runs #6 to #13), while the test suite passed locally
the whole time.

**Detection.** The red column in the Actions list, flagged when the
deploy pipeline's first runs made the board worth reading closely.

**Troubleshooting.** Read ci.yml: it runs pip check, ruff check,
ruff format --check, then pytest. Reproduced each step locally:
pip check clean, ruff check clean, pytest 13 passed, but
ruff format --check reported 7 files would be reformatted.

**Root cause.** The workflow fails at the formatting gate and never
reaches the tests. The database persistence code that landed on
Nov 26 was never run through ruff format, and every later commit
inherited the same unformatted files.

**Resolution.** Ran ruff format over the repo and committed the
result (f9613c4). SmartLead CI #14 passed, the first green run
since Nov 26; the same push also ran the new deploy pipeline
green end to end (revision ca-smartlead--0000005).

**Prevention.** Format before committing (ruff format .), the same
way the gitleaks hook guards secrets. A red CI that stays red
becomes wallpaper: the board only protects the project while
someone still believes it.

**Status.** Resolved 2026-12-08.
