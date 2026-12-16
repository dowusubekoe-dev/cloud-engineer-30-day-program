# Scaling Write-Up v1

## What I tested

SmartLead is a lead-capture API I built with FastAPI, running on Azure
Container Apps with Azure Database for PostgreSQL and Azure Managed Redis,
both reachable only over private networking. The app ran with a minimum of
1 and a maximum of 3 replicas. I load tested it with k6, ramping from 10 to
50 to 100 virtual users with two-minute holds at each level, about ten
minutes per run. The traffic mix was roughly 75% reads and 25% writes
against the leads endpoint. I wanted to find out what breaks first under
load: the app, the database, or the scaling behaviour.

## What Run 1 exposed

Nothing errored. All 13,551 requests succeeded. What broke was latency,
and it broke in a pattern: p95 was 425 ms at 10 users, 1,073 ms at 50, and
2,528 ms at 100, crossing my 1.5-second threshold. The ramp-down stage was
slower than the 100-user hold, which told me the problem was growing with
the data, not just with the traffic. Splitting the 100-user stage by method
confirmed it: reads had a p95 of 2,837 ms while writes sat at 804 ms. One
unloaded read after the run returned the entire 3,384-row table, 548 KB,
in 1.63 seconds. The endpoint had no pagination.

## Why the cache did not save it

The endpoint already had Redis cache-aside from earlier work, with a
60-second TTL and invalidation on every write. Under load, about five
writes per second kept invalidating the cached page, so most reads went
back to the database anyway. And even a cache hit shipped the same 548 KB
payload. The bottleneck was response size, not cache misses.

## The one change

I changed one thing: pagination, applied in the database query. The list
endpoint now takes a limit (default 100, validated between 1 and 500) and
an offset (default 0), and invalid values return 422. Cache keys became
per page, and a write now clears every cached page. I wrote the hypothesis
down before testing again: a quiet read should drop to about 16 KB, p95
should come back under 1.5 seconds at the same load, data transferred
should fall to a fraction of the first run's 2.8 GB, and the error rate
should stay at zero. Thirteen tests passed and the change deployed through
the same pipeline as every other change.

## What Run 2 proved

Every prediction landed. The same test produced 17,683 requests with zero
failures, more throughput than Run 1 in the same ten minutes. Overall p95
was 462 ms. The stage holds were 444 ms at 10 users, 494 ms at 50, and
445 ms at 100, and the ramp-down, the worst stage in Run 1, came back at
458 ms. A quiet read returned 100 rows in 16,211 bytes, down from 548 KB.
Data received fell from 2.8 GB to 218 MB. The latency curve was flat,
because latency no longer grew with the size of the table.

## The scale rule, and what Run 3 corrected

Only then did I write the scaling rule, from the Run 2 evidence: at the
hardest stage the app served about 59 requests per second with a flat
p95, roughly 8 concurrent requests per replica on average. The old
behaviour, scaling to 3 replicas within a minute at 10 users, came from
the platform default threshold, not from need. I set a custom HTTP rule
at 50 concurrent requests per replica in Terraform, keeping a minimum of
1 replica because of cold starts and a maximum of 3 as burst headroom.
Run 3, the same test again, held a p95 of 440 ms with zero failures, but
it corrected one of my predictions: a second replica was added at the
ramp to 100 users, peaking at 2 of 3. The scaler reacts to in-flight
peaks, not averages. I kept the threshold at 50. Raising it to force a
single replica would have been tuning to the test, and whether one
replica alone holds the 100-user stage is something I have not proven.

## The drift incident

The first Terraform plan for the scale rule contained a second change I
had not asked for: the container image, from the current commit build
back to the latest tag, which pointed at a week-old image. The apply went
through before I caught it, and the new revision ran the old code. I
proved the rollback by behaviour, not by config: the pagination
parameters were gone from the API spec and invalid limits stopped
returning 422. I restored the correct image directly, verified the
behaviour was back, and then fixed the cause. The deployment pipeline
owns the image tag; Terraform owns the infrastructure configuration.
A lifecycle rule in Terraform now enforces that split, so the two tools
cannot fight over the same field again.

## What I would do next

With real traffic I would revisit the threshold using observed
concurrency rather than a synthetic test, and I would watch the database
connection budget as replicas grow, since each replica carries its own
pool. Offset pagination is right for this table size; at much larger
sizes I would move to cursor pagination, because deep offsets get
expensive. What I deliberately did not do: no extra replicas without
evidence, no CPU-based scaling rule for a bottleneck that was never CPU,
and no platform change in the middle of a measurement.
