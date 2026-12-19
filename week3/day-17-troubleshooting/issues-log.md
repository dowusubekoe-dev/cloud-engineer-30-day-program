# Day 17 issues log

Three deliberate breaks, each run as an incident: symptom, evidence, root cause, fix.

## Issue 1: New pod stuck in ImagePullBackOff after an image change

**Symptom.** After `kubectl set image` to `dbekoe1/lab-app:9.9.9`, the replacement pod sat at 0/1, cycling ErrImagePull and ImagePullBackOff. The two running pods were unaffected.
**Detection.** `kubectl describe pod` on the stuck pod, Events section.
**Troubleshooting.** The events showed the kubelet pulling the image four times and failing with `failed to resolve image: docker.io/dbekoe1/lab-app:9.9.9: not found`, then backing off. The registry answered, so this was not a network or authentication failure.
**Root cause.** The tag 9.9.9 does not exist in the `dbekoe1/lab-app` repository. The deployment was pointed at an image that was never published.
**Resolution.** `kubectl rollout undo deployment/lab-app` returned the deployment to the previous revision (image 1.0.0); the stuck pod was deleted and the endpoints matched the pre-break baseline.
**Prevention.** Verify a tag exists in the registry before referencing it (Hub page or API), and treat a rollout's new pods as unproven until one reports Ready. Rollback is the first fix for a bad image change, not a redeploy.
**Status.** Resolved.
STAR: yes

## Issue 2: Replacement pod in CrashLoopBackOff after a Secret change

**Symptom.** After the Secret was patched and the rollout restarted, the replacement pod entered CrashLoopBackOff, restart count climbing (5 within about 4 minutes), while the two original pods kept serving.
**Detection.** `kubectl logs` on the crash-looping pod.
**Troubleshooting.** The logs ended in `sqlalchemy.exc.ArgumentError: Could not parse SQLAlchemy URL from string 'not-a-url'`, raised at import time. Supporting clue: `kubectl describe secret` showed the `DATABASE_URL` value at 9 bytes against a 45-byte baseline; the value itself is never displayed.
**Root cause.** The application builds its SQLAlchemy engine at module level from `DATABASE_URL`. The patched value was not a parseable URL, so the process exited before it could serve, and the kubelet restarted it into the same failure.
**Resolution.** Patched the Secret back to the well-formed placeholder value and restarted the rollout. Fresh pods started cleanly, 1/1 Running, 0 restarts, endpoints restored.
**Prevention.** Configuration changes deserve the same review as image changes: validate the shape of a value before it reaches the cluster, and remember that a Secret or ConfigMap patch does nothing to running pods until they restart. A dead-but-well-formed URL would not have produced this failure; this app connects lazily, so only a malformed value is fatal at startup.
**Status.** Resolved.
STAR: yes

## Issue 3: Service up, pods healthy, endpoints empty

**Symptom.** The application stopped receiving traffic through the Service while both pods showed 1/1 Running with 0 restarts and passing probes.
**Detection.** `kubectl get endpoints lab-app` showed `<none>` where the baseline listed both pod IPs.
**Troubleshooting.** The pods' labels were unchanged (`app: lab-app`); the Service's selector had been changed to `app: lab-app-v2`, which matches no pods. With no matching pods, the endpoints controller has nothing to publish.
**Root cause.** A Service routes by label selector, not by name or namespace proximity. A one-word selector drift silently disconnects a healthy workload.
**Resolution.** Patched the selector back to `app: lab-app`; endpoints repopulated within seconds and the in-cluster curl to `http://lab-app/health` returned the healthy JSON.
**Prevention.** When traffic fails but pods are healthy, read the endpoints object before touching the pods. Selector and label changes belong in reviewed manifests, not ad-hoc patches, outside an exercise like this one.
**Status.** Resolved.
STAR: yes
