# Day 22 issues log: observability

All entries from the 2026-12-21/22 session, verified against the
cluster, the repo, or the tool named in the entry.

### 1. New pod repeatedly killed during rollout (probe timeout)

- Symptom: the new pod on k8s-worker-2 looped through restarts
  (exit 137) while the old pod kept serving; Argo read Healthy.
- Detection: restart counts during the GitOps rollout. The new
  image had already answered `/health` in-cluster and its JSON
  lines were in the logs, which cleared the code.
- Troubleshooting: metrics-server was in CrashLoopBackOff,
  argocd-server was 0/1, and the ingress controller had restarted
  minutes earlier, all on the same node, which still reported
  Ready with no pressure conditions.
- Root cause: the node was starved below the kubelet's view. The
  app's liveness probe had a 1-second timeout; on the starved
  1-CPU node the app missed that window three times and the
  kubelet killed the container. Exit 137 was the probe kill, not
  a crash and not OOM.
- Resolution: chart fix shipped the same day (commit 47da255):
  a startupProbe (failureThreshold 30) protects boot, and the
  liveness timeout is 5 seconds. Proven live: the next rollout
  completed with both pods at 0 restarts.
- Prevention: never let a liveness probe judge a booting
  container; check host and VM load before blaming the app when
  several unrelated tenants on one node flap together.
- Status: resolved.
- STAR: yes.

### 2. metrics-server CrashLoopBackOff on worker-2

- Symptom: `kubectl top` failed; metrics-server showed 12, then
  14, restarts.
- Root cause: the same node starvation as entry 1. metrics-server
  feeds `kubectl top` and the HPA, so its absence degrades
  autoscaling while looking like a tooling glitch.
- Resolution: recovered with the node resize (entry 5). Proof:
  at the 2026-12-22 09:24 UTC restore check the HPA served a live
  CPU reading (11%/60%), which is impossible without
  metrics-server data.
- Prevention: LabAppMetricsMissing now alerts on the
  observability path itself going dark.
- Status: resolved.
- STAR: yes.

### 3. HPA scaled to 4 replicas; Argo OutOfSync (by design)

- Symptom: 4 pods ran the new image instead of 2; Argo reported
  OutOfSync / Healthy.
- Root cause: the HPA scaled up on the cold-start CPU spike.
  Git says 2, the HPA says 4, and with selfHeal off by design
  (Day 21: Argo and the HPA must not fight over replicas) Argo
  reports the divergence instead of correcting it.
- Resolution: none needed; it settled back toward the floor.
- Status: explained.
- STAR: no.

### 4. Push of the chart commit failed on DNS, then succeeded

- Symptom: `git push` of 3d1de92 failed with "Could not resolve
  hostname github.com"; gitleaks was clean, the commit safe
  locally.
- Root cause: transient DNS failure on the site uplink, the same
  flapping family seen Dec 19-21.
- Resolution: plain retry succeeded unchanged. Argo picked the
  commit up on its own.
- Prevention: none available locally; the two-commit order
  (verify the registry SHA before the chart change) kept the
  delay harmless.
- Status: resolved.
- STAR: no.

### 5. Argo CD repo-server probe-killed; sync stalled for an hour

- Symptom: the scrape-annotation commit (42b54d4) sat unsynced
  for over an hour. Refreshes, including a hard refresh, had no
  effect. Grafana crashlooped in the same window (exit code 2;
  the log text was never captured, recorded honestly as
  undiagnosed).
- Detection: pod events on argocd-repo-server: CrashLoopBackOff,
  39+ restarts, liveness failures x37, readiness x525, exit 143
  (SIGTERM from kubelet kills), health endpoint connection
  refused. argocd-server reached 47 restarts.
- Root cause: the workers were starved at 1 vCPU and about 1 GB.
  The repo-server could not answer its own probes in time, so
  the kubelet kept killing the one component Argo needs to
  fetch and render manifests. Nothing was wrong with the commit,
  the repo, or the refresh.
- Resolution: probe timings patched live on the repo-server
  (liveness timeout 10s, failureThreshold 5, readiness timeout
  10s, plus a startupProbe), then Derek's call: resize both
  workers to 2 vCPU / 2048 MB. The Vagrantfile gained a
  60-second stagger trigger after the control plane after two
  wedged VM boots (each recovered on a solo retry). Verified
  after: all nodes 2 CPU / about 1.92 GiB from the guests
  themselves, Argo Synced/Healthy at 42b54d4, both lab pods
  scraped with health up.
- Prevention: platform components get resource requests and
  probe timings sized for the nodes they run on, and Argo's
  install gets codified with the probe patches (Day 23
  housekeeping, kustomize). The probe patches exist only in the
  live cluster until then. Also: check heartbeat freshness
  before reading a node object as live state; a stale object
  briefly reported worker-2 at its old size when the guest had
  never finished booting.
- Status: resolved; codification carried to Day 23.
- STAR: yes.

### 6. Alertmanager receiver set by a field that does not exist

- Symptom: a helm upgrade adding an ntfy receiver exited
  cleanly ("Upgrade complete"), but the Alertmanager API still
  showed the chart's default receiver.
- Root cause: the upgrade set `alertmanager.configFromSecret`.
  In chart prometheus-31.3.1 that field belongs to the
  Prometheus server section; the Alertmanager subchart has no
  such setting and builds its config from the
  `alertmanager.config` values map. The chart source settled it.
- Resolution: receiver supplied through a local values override
  file in the home directory (never committed; the ntfy topic
  stays out of the repo), upgrade re-run, loaded config read
  back from the Alertmanager API: receiver `ntfy`, webhook URL
  masked as `<secret>` by the API, `send_resolved: true`. The
  stray Secret from the first attempt was deleted.
- Prevention: a clean helm exit proves the release rendered,
  not that a setting exists. Verify the loaded config in the
  component's own API before building on it.
- Status: resolved.
- STAR: yes.

### 7. Metrics and JSON logging are blind to raised exceptions

- Symptom: a controlled burn sent 31 requests to
  `GET /api/v1/leads`. Every one returned HTTP 500 (the handler
  queries the database behind the dummy `db.invalid` Secret;
  tracebacks point at `list_leads`). Prometheus held no series
  for the path at all, and the pods' JSON logs held no lines
  for the requests. LabAppHighErrorRate could not fire.
- Root cause: the logging/metrics middleware records a request
  after `call_next` returns a response. A handler that raises
  never returns one: the exception passes through the middleware
  to Starlette's outer error handler, which produces the 500.
  Uvicorn's plain-text access line and the traceback were the
  only records.
- Resolution: carried to Day 23 as its opening fix: record
  status 500 and the metrics in an exception path in the
  middleware, then re-raise; rebuild, redeploy, re-burn. The
  Day 22 alert proof was completed the same night through
  LabAppMetricsMissing instead (fired 09:18:26 UTC, resolved
  09:24:26 UTC, both notifications received via ntfy).
- Prevention: an observability claim is only as good as its
  worst failure path. Test the error path, not just the happy
  path, before calling a burn a proof.
- Status: open, Day 23 opener.
- STAR: yes.

### 8. First burn attempt ran in the wrong shell (HTTP 000)

- Symptom: the probe and loop printed HTTP 000 and "burn done";
  zero requests reached the app.
- Root cause: the commands ran in the WSL shell, where
  `127.0.0.1:31746` is WSL's own dead localhost. The working
  route is inside k8s-worker-1, where the same address is the
  node's ingress NodePort. WSL also has no route to the
  host-only node IPs (172.16.10.3 returned "No route to host"
  earlier the same night), which is why the originally planned
  curls could never have landed from WSL.
- Resolution: re-ran from worker-1 after checking the prompt
  read `vagrant@k8s-worker-1`; probe returned HTTP 500 and the
  real burn proceeded (entry 7).
- Prevention: check the prompt before curling, and treat
  HTTP 000 as "never connected," never as an application
  response.
- Status: resolved.
- STAR: no.

### 9. Grafana pod probe-killed once during password rotation

- Symptom: after the rotation upgrade (release revision 2),
  the new Grafana pod was killed by its liveness probe during
  boot (health endpoint connection refused while Grafana 12
  was still starting modules), restarted once, then reached
  1/1 and stayed.
- Root cause: the chart's default liveness timing against a
  slow-booting Grafana on a small node; the same pattern as
  entry 1, in a chart that ships no startupProbe.
- Resolution: none needed; second boot completed. Rotation
  verified by an API login with the new password (HTTP 200).
  The new password lives only in a local values file in the
  home directory (mode 600), never in chat or the repo.
- Prevention: if it recurs, give Grafana the same startupProbe
  treatment through chart values.
- Status: resolved.
- STAR: no.
