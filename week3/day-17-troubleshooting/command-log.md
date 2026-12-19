# Day 17 command log - Troubleshooting (2026-12-19)

Instructor mode: every break was diagnosed from evidence before its fix ran.
All commands in the `lab` namespace with KUBECONFIG=~/.kube/config-lab.

```bash
# Baseline (captured before any break)
kubectl -n lab get pods,svc,endpoints
kubectl -n lab get deploy lab-app -o jsonpath='{.spec.template.spec.containers[0].name}{"\n"}'
kubectl -n lab describe secret lab-app-secret
```

Result: 2 pods 1/1 Running, 0 restarts; Service 10.97.157.138:80; endpoints 192.168.140.6:8000, 192.168.230.5:8000; container name `lab-app`; Secret key DATABASE_URL, 45 bytes.

```bash
# Break 1: nonexistent image tag
kubectl -n lab set image deployment/lab-app lab-app=dbekoe1/lab-app:9.9.9
kubectl -n lab get pods
kubectl -n lab describe pod lab-app-65d4fd6c7f-s484j
```

Result: new pod Pending -> ErrImagePull -> ImagePullBackOff. Describe events: four pulls, `docker.io/dbekoe1/lab-app:9.9.9: not found`, then BackOff. Old pods untouched.

```bash
# Fix 1: roll back
kubectl -n lab rollout undo deployment/lab-app
kubectl -n lab rollout status deployment/lab-app
kubectl -n lab get pods,svc,endpoints
```

Result: rolled back; stuck pod Terminating; endpoints identical to baseline.

```bash
# Break 2: malformed secret value, then restart so pods pick it up
kubectl -n lab patch secret lab-app-secret --type merge -p '{"stringData":{"DATABASE_URL":"not-a-url"}}'
kubectl -n lab rollout restart deployment/lab-app
kubectl -n lab get pods
kubectl -n lab logs lab-app-7869fd959-qcfvw
```

Result: replacement pod CrashLoopBackOff, restarts climbing to 5. Logs end with `sqlalchemy.exc.ArgumentError: Could not parse SQLAlchemy URL from string 'not-a-url'`. (The placeholder values in this log are the exercise's own test strings, not credentials.)

```bash
# Fix 2: restore the well-formed value, restart again
kubectl -n lab patch secret lab-app-secret --type merge -p '{"stringData":{"DATABASE_URL":"postgresql://lab:labpass@localhost:5432/labdb"}}'
kubectl -n lab rollout restart deployment/lab-app
kubectl -n lab rollout status deployment/lab-app
kubectl -n lab get pods,svc,endpoints
```

Result: successfully rolled out; two fresh pods 1/1 Running, 0 restarts; endpoints repopulated with the new pod IPs (192.168.140.10:8000, 192.168.230.6:8000); Secret back to 45 bytes.

```bash
# Break 3: selector drift on the Service
kubectl -n lab patch service lab-app --type merge -p '{"spec":{"selector":{"app":"lab-app-v2"}}}'
kubectl -n lab get pods,svc,endpoints
```

Result: pods unchanged and healthy; endpoints lab-app showed `<none>`.

```bash
# Fix 3: restore the selector, then the closing proof
kubectl -n lab patch service lab-app --type merge -p '{"spec":{"selector":{"app":"lab-app"}}}'
kubectl -n lab get endpoints lab-app
kubectl -n lab run curl-test --image=curlimages/curl --rm -i --restart=Never -- curl -s http://lab-app/health
```

Result: endpoints repopulated (192.168.140.10:8000, 192.168.230.6:8000); curl returned {"status":"healthy","service":"crewsite-smartlead","version":"0.1.0"} through the Service. Cluster left exactly at the Day 16 baseline state.
