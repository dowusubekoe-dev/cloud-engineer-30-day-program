# Days 15-18 preflight: three gaps in the written plan

Checked against the program README (Days 15-18) before the session, so these do not surface hours in. Instructor mode stands: Derek runs the commands, one verified step at a time. This sheet only names the hold points.

## 1. Day 18 HPA will not scale without metrics-server

The README's Day 18 goes straight to `kubectl autoscale`, but an HPA reads CPU from metrics-server. On a kubeadm lab that is usually not installed, so the HPA sits at `<unknown>/60%` and never scales, no matter how much load the busybox loop generates.

Hold point, early on Day 16 while the cluster is up (two minutes, saves Day 18):

```bash
kubectl top nodes
```

- If that returns numbers, metrics-server is already there. Nothing to do.
- If it errors, install it then, not on Day 18:

```bash
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
# kubeadm kubelets use self-signed serving certs, so metrics-server needs this flag on a home lab:
kubectl -n kube-system patch deploy metrics-server --type=json \
  -p '[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]'
kubectl top nodes   # verify before moving on; give it a minute to come up
```

The CPU request the HPA math depends on is already in the Day 16 deployment (`requests.cpu: 100m`), so 60% means 60m per pod. That part is sound.

## 2. Day 18 ingress-nginx will sit Pending on the home lab

The README installs ingress-nginx with chart defaults, which create a LoadBalancer service. The 3-node lab (172.16.10.0/24) has no cloud load balancer to assign an external IP, so the service stays `<pending>` and the ingress test stalls.

Fix at install time, one flag:

```bash
helm install ingress-nginx ingress-nginx/ingress-nginx -n ingress-nginx --create-namespace \
  --set controller.service.type=NodePort
kubectl -n ingress-nginx get svc   # note the http NodePort (30000-32767 range)
```

Then test through a node IP plus that NodePort, with the Host header your ingress rule expects. Log the NodePort in the Day 18 notes so the evidence is reproducible.

## 3. Day 16 leaves the ConfigMap, Secret, and Service port undefined

The README deployment references `lab-app-config` and `lab-app-secret` via `envFrom`, and Day 18's load generator calls `http://lab-app/health`, but the plan never says:

- **What config the app actually needs to start.** Decide this before Day 16, from the app code, not by trial and error in the cluster. If SmartLead starts cleanly with no database (health endpoint up, DB calls failing only when used), a placeholder ConfigMap is honest for a lab deployment, and Day 17 Break 2 (dead database URL) still works as designed. If it crashes without a real `DATABASE_URL`, Day 16 needs a database decision first, and that changes the day's shape. Worth settling while Day 15's image builds.
- **The Service port.** `http://lab-app/health` only works if the Service maps port 80 to containerPort 8000. Write `service.yaml` that way on Day 16 (`port: 80`, `targetPort: 8000`, selector `app: lab-app`) and Day 18's loadgen works as written.
- **The Secret value.** Create it in the cluster, never as a real value in a committed file:

```bash
kubectl -n lab create secret generic lab-app-secret --from-literal=APP_SECRET=<lab-only-value>
```

Commit only a `secret.example.yaml` with a placeholder. That also makes Day 19's "move the secret out of Git" step a non-event instead of a history cleanup.

## Smaller Day 15 notes

- Write `.dockerignore` before the first build, and check the copied `app/` snapshot for `.env` files or `__pycache__` before anything is pushed to Docker Hub. A public image with a baked-in `.env` is the one mistake today that cannot be unpublished cleanly.
- Re-running the Step 1 copy command nests `app/app`. If the listing looks doubled, that is why.
- If `docker build` fails pulling `python:3.12-slim` with a credential-helper error, that is the known `credsStore: desktop.exe` config in WSL. The workaround is `DOCKER_CONFIG=/tmp/docker-cfg` for the build; note that `docker login` for the push then stores credentials under that same config dir, so use it consistently for build, login, and push, or fix the helper first.

## Suggested order tweak

Nothing above changes the Day 15 to 18 sequence. It only moves three discoveries earlier: metrics-server check and config decision on Day 16, NodePort flag at the Day 18 ingress install. Days 15 and 16 remain the core; 18 stays the stretch.
