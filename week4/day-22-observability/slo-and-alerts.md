# Day 22: SLO and alerting note

Filed 2026-12-22 at close-out, from evidence verified in the session.

## What is measured

Every application request that returns a response emits one
structured JSON log line with six fields: `level`, `msg`, `method`,
`path`, `status`, `ms`, and increments `http_requests_total` and
`http_request_duration_seconds` in the same middleware. Uvicorn's own
startup and access lines remain plain text, so the honest claim is
"application request logs are structured JSON," not "every line the
process prints is JSON."

One measured gap, found by the Day 22 burn itself: a handler that
raises instead of returning a response (the `/api/v1/leads` database
failure) bypasses the middleware entirely. Those 500s produced no
JSON line and no counter increment. Until the Day 23 middleware fix
(record on exception, then re-raise) ships, the SLI undercounts
exactly the worst failures. This note does not hide that; it is
issues-log entry 7.

## Availability SLI

- Good events: requests with a non-5xx status.
- Total events: all requests excluding `/health` and `/metrics`.
- Why the exclusions: kubelet probes hit `/health` continuously and
  Prometheus scrapes `/metrics` every 30 seconds. Including either
  would let machine traffic dominate the rate and hide user-facing
  failures.
- A 404 is not a server error and counts as a good event; only 5xx
  counts against the SLO.

## Latency SLI

- p95 of `http_request_duration_seconds`, same population.

## SLO targets (lab statement)

- Availability: 99% good events over a rolling 30-day window.
- Latency: p95 under 500 ms over the same window.

Lab volume is synthetic (the controlled ingress proof was 31
requests each to `/` and `/docs`, split across both pods), so these
targets state intent and define the alert math; they do not prove a
production SLO.

## Alert rules (as shipped in prometheus-values.yaml)

1. **LabAppHighErrorRate.** 5xx share above 5% of non-`/health`,
   non-`/metrics` requests over 10 minutes, minimum 20 requests,
   held for 2 minutes. Not yet fired in anger: the burn that was
   meant to trip it exposed the middleware gap above instead.
2. **LabAppHighP95Latency.** p95 above 0.5 s for 10 minutes.
3. **LabAppMetricsMissing.** `absent(http_requests_total)` for
   5 minutes. **Proven end to end 2026-12-22:** deployment scaled
   to 0, alert fired 09:18:26 UTC, resolved 09:24:26 UTC.

## Notification path

Alertmanager routes to an ntfy webhook receiver (topic kept out of
the repo; the receiver config lives in a local values override in
the home directory, applied with `helm upgrade -f`, never
committed). `send_resolved` is on, group wait 10 seconds. Both the
firing and resolved notifications for LabAppMetricsMissing were
received and read back from the topic feed. A clean helm exit is
not proof a setting loaded; the loaded config was read from the
Alertmanager API before the burn (issues-log entry 6).

## First-look notes

- Errors up, latency flat: check the newest deploy first (image tag
  vs. the last verified pipeline SHA), then restart counts and
  probe kills. Day 22's own incidents were this shape twice:
  failures with a healthy app, caused below the app.
- Latency up, errors flat: check saturation (CPU against the 500m
  limit, replicas against the HPA ceiling), then node health. A
  starved 1-CPU worker presented this way before the resize.
- No data at all: check whether the thing that is down is the
  observability path itself (scrape targets, metrics-server, the
  repo-server pattern from entry 5) before concluding the app is
  down.
