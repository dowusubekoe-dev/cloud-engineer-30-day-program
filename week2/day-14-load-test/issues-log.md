# Day 14 issues log: load test and scale rules

## Issue 1: programme plan targets an endpoint the live app does not have
- **Found:** 2026-12-15, pre-flight, before any load was generated.
- **Symptom:** the week 2 README locustfile calls GET/POST /api/leads. The live app answers 404 on /api/leads and on /.
- **Ground truth:** the running app OpenAPI spec (/openapi.json) lists exactly three routes: GET /health, GET /api/v1/leads, POST /api/v1/leads. POST body schema LeadCreate: name and email required; phone, source, service_interest optional.
- **Fix:** the Day 14 k6 scripts target /api/v1/leads. The README sketch is a plan, not the API; the live spec wins.
- **Lesson:** verify the route table from the running app before writing a load test. A test against a 404 would have produced perfect-looking, meaningless numbers.

## Issue 2: gh CLI reports 401 Bad credentials on gh run watch
- **Found:** 2026-12-16, right after the pagination push (commit d230308).
- **Symptom:** commit (gitleaks hook: no leaks found) and push both succeeded, but gh run watch failed with "HTTP 401: Bad credentials".
- **Diagnosis:** the local gh CLI stored token is stale. The failure is in the observation tool, not the pipeline: the push had already triggered the workflows on GitHub.
- **Proof:** Azure shows revision ca-smartlead--0000006 created 2026-12-16T06:50:17Z, Active, Healthy. The deploy completed without gh working.
- **Fix when convenient:** run gh auth login again in WSL. Until then, watch runs in the GitHub Actions tab or verify outcomes on the Azure side.
- **Lesson:** separate "the thing failed" from "my window into the thing failed." Verify at the system of record (here, Azure) before concluding a deploy broke.

## Issue 3: scale-rule plan hides an image rollback (drift, caught at plan review)
- **Found:** 2026-12-16, reading the terraform plan for the custom scale rule.
- **Symptom:** alongside the scale rule, the plan proposed changing the container image from the commit-SHA tag d230308 (today's pagination build) back to :latest.
- **Ground truth (ACR manifest list):** tag latest points at a manifest created 2026-12-08, a Day 10/11-era build. Applying would have rolled the app back a week: no Redis cache-aside (Day 12), no pagination (Day 14).
- **Root cause:** two systems own the same field. The Day 13 pipeline deploys images by commit SHA; the Terraform config still carried :latest from the Day 8 hand-deployed era.
- **Outcome:** the apply went through before the warning landed (Derek had already typed yes). Revision ca-smartlead--0000007 came up Healthy on the :latest image; behavior checks proved the rollback (limit=0 returned 200 instead of 422; OpenAPI showed no limit/offset params). The scale rule itself landed correctly.
- **Recovery:** az containerapp update --image back to the d230308 SHA tag, the same mechanism the pipeline uses, then re-verify behavior (422s, OpenAPI params) and that the scale rule survived.
- **Fix against recurrence:** lifecycle ignore_changes on template[0].container[0].image in app.tf (added by Derek right after). Terraform owns the infrastructure config (including scale rules); the pipeline owns the image tag. Note the limit of the fix: ignore_changes prevents future drift corrections; it cannot undo an apply that already happened.
- **Lesson:** read every line of a plan, not just the change you came for. An in-place update can smuggle a rollback.
