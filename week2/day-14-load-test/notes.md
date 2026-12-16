# Day 14 notes: load test, break it, Week 2 checkpoint

## Goal (programme README)
Evidence. What breaks first, what one change fixes, what the numbers do.
Then write the Day 13 HTTP scale rules from the real numbers, and close
Week 2 with Scaling Write-Up v1 in my own words.

## Verified starting state (2026-12-15, pre-flight)
- App: ca-smartlead, revision ca-smartlead--0000005, Running, 1 replica.
- URL: https://ca-smartlead.gentlesky-1de2e824.eastus2.azurecontainerapps.io (port 8000)
- Scale today: min 1, max 3, NO custom scale rules (rules: null).
- Routes (from live /openapi.json): GET /health, GET /api/v1/leads, POST /api/v1/leads.
- DB pool per replica (Day 12): pool_size 10 + max_overflow 5, pool_timeout 30s.
  At max 3 replicas that is up to 45 app connections against PostgreSQL.
- Tool: k6 v2.4.0 (~/.local/bin/k6). The README sketch uses Locust; the
  traffic mix and ramps are kept, the tool is k6 per the Day 13 decision.

## Test design
- Mix: ~75% GET /api/v1/leads, ~25% POST /api/v1/leads, think time 0.5-2s.
- POSTs use unique emails and source "k6-loadtest" so test rows can be
  found and deleted afterwards: DELETE FROM leads WHERE source = 'k6-loadtest';
- Ramps: 10 VUs (hold 2m), 50 VUs (hold 2m), 100 VUs (hold 2m), down. ~10 min.
- Watch during the run: replica count, HTTP errors, p95 latency,
  PostgreSQL connections. Record per-stage numbers below.

## Run 1 (baseline, no scale rules)
| Stage | p95 latency | Error rate | Replicas seen | Notes |
|-------|-------------|------------|---------------|-------|
| 10 VU | 425ms (hold) | 0% | 3 (hit max during the ramp to 10) | avg 348ms |
| 50 VU | 1,073ms (hold) | 0% | 3 | avg 633ms |
| 100 VU| 2,528ms (hold) | 0% | 3 | avg 1,137ms, max 8,445ms |

Full run: 13,551 requests, 0 failed, checks 13,551/13,551. Overall p95 2.39s
crossed the 1.5s guardrail; error-rate guardrail held. Data received: 2.8 GB.
Ramp-down stage was SLOWER than HOLD 100 (avg 1,367ms, p95 3,051ms) even
though load was falling: the table kept growing, so responses kept growing.
HOLD 100 split: GET avg 1,362ms / p95 2,837ms vs POST avg 412ms / p95 804ms.
After the run: 3,384 rows in leads; one GET /api/v1/leads returns 548 KB
and takes 1.63s with no load on the app at all.

What broke first: nothing errored. Latency on GET /api/v1/leads broke:
the endpoint returns the entire leads table on every call, with no
pagination, so every POST made every later GET slower. The write path
(POST) stayed fast all run, and the DB pool never failed a request.

## The one change (exactly one)
Change: paginate GET /api/v1/leads. Add limit (default 100, capped) and
offset (default 0), applied in the SQL query, not sliced in Python. The
cache key must carry limit and offset so pages do not collide; a POST
invalidates all page keys. Response shape stays a JSON list.
Reason from Run 1 numbers: the endpoint already had Redis cache-aside
(Day 12), but ~5 POSTs/second kept invalidating it, and even a hit ships
the whole 548 KB table. Pagination cuts a response to ~16 KB on hits and
misses alike. Derek approved this as the one change on 2026-12-15.
Hypothesis, recorded before Run 2: single quiet GET about 16 KB and well
under the 1.63s measured after Run 1; Run 2 p95 back under the 1.5s
threshold at the same 10/50/100 stages; data received a small fraction
of 2.8 GB; error rate stays 0.00%. Test rows are NOT deleted before
Run 2, so the table size matches Run 1 conditions.

## Run 2 (after the change)
| Stage | p95 latency | Error rate | Replicas seen | Notes |
|-------|-------------|------------|---------------|-------|
| 10 VU | 444ms (hold) | 0% | (not re-checked) | avg 390ms |
| 50 VU | 494ms (hold) | 0% | | avg 393ms |
| 100 VU| 445ms (hold) | 0% | | avg 383ms, max 1,723ms |

Full run: 17,683 requests (Run 1: 13,551 in the same 10 minutes), 0 failed.
Overall p95 462ms, threshold p95 < 1.5s PASSED. Data received 218 MB
(Run 1: 2.8 GB). The latency curve is flat: every stage, including
ramp-down, sits between 437ms and 494ms p95. HOLD 100 split: GET p95
461ms (Run 1: 2,837ms), POST p95 243ms (Run 1: 804ms).

Difference: stage-matched p95, Run 1 -> Run 2: 10 VU 425 -> 444ms (a
wash), 50 VU 1,073 -> 494ms, 100 VU 2,528 -> 445ms, ramp-down 3,051 ->
458ms. The degradation pattern is gone, not just reduced: latency no
longer grows with load or with table size. Hypothesis verdict: quiet
GET 16,211 bytes as predicted; p95 back under the 1.5s threshold;
data received 7.8% of Run 1; error rate stayed 0.00%. One change,
measured. Remaining Day 14 work: delete the k6 test rows, write the
Day 13 scale rules in Terraform from both runs, Scaling Write-Up v1,
and the two-minute drill recording.

## Scale rules written from the numbers
- Rule:
- Applied in Terraform (app.tf), commit:

## Scaling Write-Up v1 (my own words, Week 2 checkpoint)
(To write at the end: what broke, what I changed, what the numbers did.)

## Drill
Two-minute scaling story, recorded: (file name when done)
