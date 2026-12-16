# Day 14 command log

## Pre-flight (2026-12-15)
- az containerapp show -n ca-smartlead -g rg-smartlead: FQDN, port 8000, min 1 / max 3, rules null, revision ca-smartlead--0000005, Running.
- curl /health -> 200 (0.69s); /api/leads -> 404; / -> 404.
- curl /openapi.json -> routes: GET /health, GET /api/v1/leads, POST /api/v1/leads. LeadCreate requires name + email.
- az containerapp replica list: 1 replica running.
- k6 version: v2.4.0.

## Session commands (Derek)
(to log as we go)

## Step 1: smoke test (Derek, 2026-12-15)
- k6 run loadtest/smoke.js: 10 iterations, 1 VU, 14.3s.
- Checks 30/30 passed: GET /health 200, GET /api/v1/leads 200, POST /api/v1/leads 2xx.
- http_req_failed 0.00%. http_req_duration avg 210ms, p(95) 231ms (from Ghana to eastus2; includes WAN latency).
- Evidence: screenshots/day14-smoke-test-terminal.png

## Step 2: Run 1 (k6; analysis from run1.json)
- 13,551 requests over 10m34s, 0 failed. p95 by stage: 10 VU 425ms, 50 VU 1,073ms, 100 VU 2,528ms.
- Replicas: 1 -> 3 during the ramp to 10 VU (created 12:20:02Z and 12:20:32Z), stayed at max.
- GET /api/v1/leads after the run: 548 KB, 3,384 rows, 1.63s unloaded.
- Screenshots: day14-smoke-test-terminal.png, day14-run1-k6-results-terminal.png (PrintWindow capture of the terminal window).

## Step 3-5: pagination build (Derek, 2026-12-15/16)
- leads.py: limit/offset Query params (default 100, cap 500), .offset().limit() in the query.
- cache.py: per-page keys leads:limit={n}:offset={n}; invalidate scans leads:* and deletes all pages.
- Code review (from git diff): logic correct; two cosmetic fixes before commit — duplicate fastapi import line in leads.py, dead LEADS_KEY constant left in cache.py.
- Local tests: 13 passed, 1 warning (StarletteDeprecationWarning about httpx in the FastAPI TestClient library itself; framework noise, not from this change).

## Step 5-6: deploy and first verification (2026-12-16)
- Commit d230308 pushed (gitleaks pre-commit: no leaks). gh run watch failed 401 (see issues log #2).
- New revision ca-smartlead--0000006 live 06:50:17Z, Healthy.
- Pagination verified against the live app: default GET = 100 rows, 16,211 bytes (Run 1 conditions: 548 KB; a 97% cut, matching the ~16 KB hypothesis). limit=5 returns 5 rows; offset=5 returns a different first row (pages distinct, order stable). limit=0 and limit=9999 return 422.

## Step 6: Run 2 (k6; analysis from run2.json)
- 17,683 requests, 0 failed, overall p95 462ms (threshold passed). Data received 218 MB vs Run 1 2.8 GB.
- Stage p95 (hold): 10 VU 444ms, 50 VU 494ms, 100 VU 445ms; flat curve, ramp-down 458ms.
- Screenshot: day14-run2-k6-results-terminal.png

## Step 7: cleanup (Derek, via container exec, 2026-12-16)
- az containerapp exec into revision 0000006; counted first: total 7,800 rows, k6 rows 7,800 (the table was entirely test data).
- Deleted 7,800 rows where source = k6-loadtest. Verified from outside: GET /api/v1/leads returns [] (2 bytes, 200).

## Step 7: cleanup (Derek, via container exec, 2026-12-16)
- az containerapp exec into revision 0000006; counted first: total 7,800 rows, k6 rows 7,800 (the table was entirely test data).
- Deleted 7,800 rows where source = k6-loadtest. Verified from outside: GET /api/v1/leads returns an empty list (2 bytes, 200).

## Step 8: scale rules in Terraform (2026-12-16)
- First plan reviewed before applying: scale rule correct, but it also proposed image d230308 -> :latest. Stopped (see issues log #3). ACR check: latest = 2026-12-08 manifest.
- Recovery verified 07:54Z: revision ca-smartlead--0000008 Healthy on the d230308 image; limit=0 and limit=9999 return 422; OpenAPI shows limit/offset; scale rule intact. Rollback fully reversed.

## Step 9: Run 3, prove-it for the scale rule (k6)
- 17,875 requests, 0 failed, overall p95 440ms. Stage p95 (hold): 10 VU 432ms, 50 VU 433ms, 100 VU 442ms. Third consecutive flat run.
- Replica evidence: revision 0000008 ran 1 replica from 07:54Z; a second was created 08:05:10Z, at the ramp to 100 users; peak 2 of 3. The "holds at 1" prediction was wrong; the latency prediction was right.
- Reading: at threshold 50 the scaler adds capacity only at genuine 100-user load, instead of maxing at 3 within a minute under the old default. Whether one replica alone holds HOLD 100 is unproven (Run 3's HOLD 100 ran on 2). Recommendation recorded: keep 50; raising the threshold to force 1 replica would be tuning to the test, not to the app.
- Screenshot: day14-run3-k6-results-terminal.png

## Step 10: Run 3 cleanup (Derek, via container exec, 2026-12-16)
- Run 3 created 4,331 rows (counted from run3.json: 4,331 POSTs, all 201). Cleanup deleted them; count reads 0.
- A diagnostic lead (source diag-check, created while verifying the empty count) was deleted; API confirms 0 rows. Table ends Day 14 empty.

## Step 11: Terraform committed (2026-12-16)
- First commit attempt blocked by the repo pre-commit fmt check (hand-typed blocks mis-indented; gitleaks passed). terraform fmt app.tf, re-staged, committed, pushed: 5583b68 on smartlead-on-azure main. Working tree clean.
- Day 14 remaining: Scaling Write-Up v1 (Derek's own words) and the two-minute drill recording.

## Step 12: Scaling Write-Up v1 (2026-12-16)
- Filed as scaling-write-up.md in this folder; content reviewed and approved by Derek. Eight sections: the test, Run 1, the cache, the one change, Run 2, the scale rule and Run 3, the drift incident, next steps.
- Remaining for Day 14: the two-minute drill recording.

## Step 13: drill script (2026-12-16)
- Two-minute drill script for "Walk me through how this app scales" drafted, reviewed, and approved. Filed as drill-script-day14.md in this folder; git check-ignore confirms it matches the repo's drill-script pattern and stays local.
- Remaining for Day 14: Derek records the drill; the day-14 folder commit.
