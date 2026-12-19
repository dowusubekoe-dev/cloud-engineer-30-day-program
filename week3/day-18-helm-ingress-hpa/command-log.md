# Day 18 command log - Helm, ingress, HPA (2026-12-19)

All commands in WSL with KUBECONFIG=~/.kube/config-lab unless noted.
Working directory: week3/k8s/ in the course repo.

```bash
# Scaffold the chart and strip it to a skeleton
helm create lab-app
rm lab-app/templates/*.yaml lab-app/values.yaml
rm -rf lab-app/templates/tests lab-app/templates/NOTES.txt lab-app/templates/_helpers.tpl
```

Result: Chart.yaml, .helmignore, and an empty templates/ folder remain. Chart.yaml and values.yaml were then written by hand (chart 0.1.0, appVersion 1.0.0; values carrying the Day 16 numbers verbatim), and the three templates were converted from the Day 16 manifests. The Secret is referenced by name only (values key secretName); no secret template exists.

```bash
# Verify the chart before it touches the cluster
chmod 600 ~/.kube/config-lab
helm lint ./lab-app
helm template lab-app ./lab-app -n lab
```

Result: lint passed (1 chart, 0 failed). The chmod removed the group/world-readable warnings Helm had printed about the kubeconfig (issues log entry 2). The rendered manifests matched the Day 16 originals field for field.

```bash
# Hand the workload over to Helm (Secret deliberately not deleted)
kubectl -n lab delete deployment/lab-app service/lab-app configmap/lab-app-config
helm install lab-app ./lab-app -n lab
helm -n lab list
kubectl -n lab rollout status deployment/lab-app
kubectl -n lab get pods,svc,endpoints
kubectl -n lab run curl-test --image=curlimages/curl --rm -i --restart=Never -- curl -s http://lab-app/health
```

Result: release lab-app revision 1, status deployed. Rollout clean, 2 pods 1/1 Running, endpoints populated, curl returned the healthy JSON. The recreated Service received a new ClusterIP (10.111.7.112).

```bash
# Prove the chart drives the workload: one values change, then back
helm upgrade lab-app ./lab-app -n lab --set replicaCount=3
kubectl -n lab get pods
helm upgrade lab-app ./lab-app -n lab --set replicaCount=2
helm -n lab history lab-app
```

Result: revision 2 ran 3 pods; revision 3 returned to 2; history shows 1 Install complete (superseded), 2 and 3 Upgrade complete (3 deployed).

```bash
# Install the ingress controller as NodePort (LoadBalancer would pend forever here)
helm repo add ingress-nginx https://kubernetes.github.io/ingress-nginx
helm repo update
helm install ingress-nginx ingress-nginx/ingress-nginx -n ingress-nginx --create-namespace --set controller.service.type=NodePort
kubectl -n ingress-nginx get pods,svc
```

Result: controller pod 1/1 Running; service NodePort with 80:31746/TCP and 443:32052/TCP.

```bash
# Ingress object (filed at week3/k8s/ingress.yaml) and the external proof
kubectl apply -f ingress.yaml
kubectl -n lab get ingress
curl -s -H "Host: lab-app.local" http://172.16.10.3:31746/health
```

Result: ingress lab-app, class nginx, host lab-app.local. The curl from WSL returned {"status":"healthy","service":"crewsite-smartlead","version":"0.1.0"}: the first request to reach the app from outside the cluster.

```bash
# Create the HPA (manifest filed at week3/k8s/hpa.yaml)
kubectl -n lab autoscale deploy lab-app --cpu-percent=60 --min=2 --max=6
kubectl -n lab get hpa
kubectl -n lab top pods
```

Result: HPA created (the --cpu-percent flag prints a deprecation warning; the modern spelling is --cpu=60%). TARGETS showed <unknown> for the first minute, the controller's first metrics sync, then real percentages; top pods confirmed metrics flowing (3-4m per pod idle).

```bash
# Generate load in-cluster and watch the autoscaler work
kubectl -n lab run loadgen --image=busybox --restart=Never -- sh -c 'while true; do wget -q -O- http://lab-app/health > /dev/null; done'
kubectl -n lab get hpa -w
```

Result, in stages as loops were added (loadgen-2 and -3, then -4 and -5, same command shape): 1 loop took utilization to 110% and replicas 2 to 4, settling at 33-56% per pod. 3 loops reached 73% and replicas 4 to 5, settling at 56-58%. With 5 loops, readings hovered at 57-64%, inside the controller's roughly 10% tolerance band around the target, and the HPA held at 5 replicas (final 59%/60%): the fixed total load dilutes across each added pod, so 5 was the computed equilibrium. Max 6 was not forced.

```bash
# Remove the load and leave the platform in its finished state
kubectl -n lab delete pod loadgen loadgen-2 loadgen-3 loadgen-4 loadgen-5
kubectl -n lab get hpa
```

Result: utilization fell back to 3% (3m per pod). Replicas hold at 5 briefly under the HPA's scale-down stabilization (about 5 minutes; its conditions show ScaleDownStabilized), then return to min 2 without intervention.
