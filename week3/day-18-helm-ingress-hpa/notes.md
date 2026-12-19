# Day 18 notes - Helm, ingress, and autoscaling (2026-12-19)

Goal: take the Day 16 workload out of hand-applied manifests and put it under proper platform management: a Helm chart as the source of truth, an ingress controller for traffic from outside the cluster, and an HPA that scales the app on CPU.

Starting state: the verified Day 17 close, identical to the Day 16 baseline, plus metrics-server already installed on Day 16, which the HPA silently depends on.

## Helm: the chart becomes the source of truth

I scaffolded a chart with `helm create`, deleted every generated template, and rebuilt it from the Day 16 manifests: `Chart.yaml` (lab-app 0.1.0, appVersion 1.0.0), a `values.yaml` carrying every number Day 16 proved (image `dbekoe1/lab-app:1.0.0`, replicaCount 2, service 80 to 8000, requests 100m/128Mi, limits 500m/512Mi, the ConfigMap values), and three templates (configmap, service, deployment). The deployment references the existing Secret by name through `secretName`; the chart contains no secret value and no secret template.

`helm lint` passed and `helm template` rendered output that matched the Day 16 manifests field for field, which is the chart's proof of fidelity before it touches a cluster.

Helm will not adopt resources it did not create, so the handover was deliberate: delete the kubectl-created Deployment, Service, and ConfigMap (the Secret stays), then `helm install`. The release came up as revision 1 with the same pods, endpoints, and in-cluster curl result as Day 16. One values change proved the chart drives the workload: `helm upgrade --set replicaCount=3` added a pod (revision 2), `--set replicaCount=2` removed it (revision 3), and `helm history` shows the full lineage. The recreated Service got a new ClusterIP (10.111.7.112); nothing noticed, because everything addresses it by DNS name.

## Ingress: the first external path into the app

ingress-nginx was installed with `--set controller.service.type=NodePort`, because the chart default (LoadBalancer) would sit pending forever on a lab with no cloud load balancer. The controller service published HTTP on NodePort 31746. An Ingress object (host `lab-app.local`, path `/` to Service lab-app port 80) plus a curl from WSL with a Host header returned the healthy JSON through worker-1's node port: traffic from outside the cluster, routed by host rule, into the Service. The ingress ADDRESS field stays empty in this setup; with NodePort you address a node directly, and that is the honest shape of ingress on bare metal without a load balancer implementation.

## HPA: scaling, the tolerance band, and the dilution ceiling

`kubectl autoscale` created an autoscaling/v2 HPA: CPU target 60% of the 100m request (so 60m per pod), min 2, max 6. The manifest is filed at `week3/k8s/hpa.yaml`. First reading showed `<unknown>` for about a minute, which is the controller waiting for its first metrics sync, not a metrics failure; `kubectl top pods` proved metrics were flowing.

Load was generated in-cluster with busybox wget loops against the Service:

- 1 loop: utilization 3% to 110%, replicas 2 to 4, then per-pod CPU settled at 33-56% across 4 pods.
- 3 loops: up to 73%, replicas 4 to 5, settling at 56-58%.
- 4 and 5 loops: readings hovered at 57-64%, replicas held at 5, final state 59%/60%.

Two behaviors are the real lesson. First, the tolerance band: the controller ignores deviations within about 10% of target, so readings of 60-64% produced no change; only a sustained escape above roughly 66% would have scaled further. Second, dilution: the load loops generate a near-fixed total request rate, so each added pod lowers the very per-pod percentage being measured. The system found its equilibrium at 5 replicas and held it, which is correct autoscaling, not a shortfall. Max 6 was left untouched by design at that point; the cap's existence was proven by configuration, and forcing it would have meant stacking generators until the diluted metric still cleared the band, proving nothing extra.

Deleting the load generators dropped utilization back to 3% (3m per pod). The replicas do not fall immediately: the HPA's scale-down stabilization (about 5 minutes, visible in its conditions as ScaleDownStabilized) holds the higher count against a brief lull, then returns the deployment to min 2 on its own. That delay is recorded here rather than waited out.

## End state

Namespace `lab` holds a Helm-managed deployment (release lab-app, revision 3), the in-cluster Secret untouched by all of it, an nginx ingress reachable at any node on port 31746 with the `lab-app.local` host rule, and an active HPA. Week 3 closes with the app packaged (Day 15), deployed (Day 16), broken and diagnosed (Day 17), and platform-managed (Day 18).
