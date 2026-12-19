# Day 17 notes - Kubernetes troubleshooting: three breaks, three layers (2026-12-19)

Goal: take the healthy Day 16 deployment and break it three deliberate ways, at three different layers of the stack, diagnosing each one from its own evidence before fixing it. The cluster was verified back to the Day 16 baseline after every break.

Baseline first, captured before anything was touched: 2 pods 1/1 Running, 0 restarts, Service ClusterIP 10.97.157.138 port 80, endpoints listing both pod IPs on 8000, container name read from the deployment (`lab-app`), Secret holding one key, `DATABASE_URL`, 45 bytes.

## Break 1: bad image tag (registry layer)

`kubectl set image` to `dbekoe1/lab-app:9.9.9`, a tag that does not exist. The new pod went Pending, then ErrImagePull, then ImagePullBackOff. The diagnosis came from `kubectl describe pod`, Events: the kubelet pulled four times and Docker Hub answered `not found`. The registry was reachable and the repository existed; the tag did not. That distinction matters, because the same symptom family with an authorization error underneath (the Day 15 push failure) has the opposite fix. The two original pods never restarted: a rolling update only retires an old pod after its replacement is Ready. Fix: `kubectl rollout undo`, which returned the deployment to the previous revision; endpoints matched the baseline again.

## Break 2: malformed secret value (config layer)

The Secret's `DATABASE_URL` was patched to the literal string `not-a-url`, then the rollout was restarted, because running pods keep the environment they started with; a Secret patch alone changes nothing until pods restart. The replacement pod went CrashLoopBackOff with climbing restart counts. The diagnosis came from `kubectl logs`: the app died at import with `sqlalchemy.exc.ArgumentError: Could not parse SQLAlchemy URL from string 'not-a-url'`, the same failure proven in a plain Docker container before the exercise, because the app builds its database engine at module level. A well-formed but dead URL does not do this; the engine connects lazily and `/health` stays green, which is why the break had to be a malformed value, not a dead one. Fix: patch the Secret back to the well-formed placeholder (45 bytes again) and restart the rollout; two fresh pods came up 1/1 with 0 restarts.

## Break 3: wrong Service selector (routing layer)

The Service selector was patched from `app: lab-app` to `app: lab-app-v2`. Nothing about the pods changed: both stayed 1/1 Running, 0 restarts, probes green. But the endpoints object emptied to `<none>`, because the selector matched no pod labels, and the in-cluster curl had nowhere to go. This is the "app is up, site is down" failure: every pod-level check passes while the service routes to nothing. Fix: patch the selector back; endpoints repopulated within seconds and the in-cluster curl returned the healthy JSON, closing the day on the same proof as Day 16.

## What the day actually taught

- Three failures, three different evidence sources: events for the pull, logs for the crash, the endpoints object for the routing. `kubectl get pods` alone shows all three as "something is wrong" and distinguishes none of them.
- Nodes and pods are different layers, and confusing them misdirects the whole diagnosis. Every node stayed Ready through all three breaks; each failure lived in the workload or its wiring.
- A change is not a fix until the baseline comparison says so. After each fix, pods, service, and endpoints were compared against the captured baseline, not just eyeballed as Running.
- State worth checking before believing a number: the Secret's value is never shown, but its byte size is, and 9 bytes versus the baseline 45 was the quiet tell in Break 2.
