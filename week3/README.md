# Week 3 (Days 15-21): containers and Kubernetes on a self-built lab

Week 3 of the [Cloud Engineer 30-Day Program](../README.md). The step-by-step
steps for every day live in the [program guide](../guide/program-guide.md);
this page is the index to the week's evidence.

The platform is a 3-node kubeadm cluster built at home: three VirtualBox VMs
(k8s-control-plane, k8s-worker-1, k8s-worker-2) on Kubernetes v1.35.9 with
Calico networking, run from WSL through Vagrant. The workload is the SmartLead
app from Week 2, carried through the full container story: packaged as a
hardened image, deployed with the core objects, deliberately broken and
diagnosed, then placed under Helm, ingress, and autoscaling. Days 15-21 completed 2026-12-19 to 20.

| Day | Build | Evidence |
|---|---|---|
| 15 | Docker refresher: multi-stage non-root image, Trivy scan with one CRITICAL (certifi) fixed by a pin bump, image published as `dbekoe1/lab-app:1.0.0` | [day-15-docker](day-15-docker), build files in [docker](docker) |
| 16 | Kubernetes core: namespace, ConfigMap, Secret (in-cluster only), Deployment with resource limits and health probes, ClusterIP Service; metrics-server installed | [day-16-kubernetes](day-16-kubernetes), manifests in [k8s](k8s) |
| 17 | Troubleshooting: bad image tag (ImagePullBackOff, fixed by rollout undo), malformed secret value (CrashLoopBackOff, diagnosed from logs), wrong Service selector (empty endpoints, healthy pods) | [day-17-troubleshooting](day-17-troubleshooting) |
| 18 | Helm chart handover (values-driven upgrades across recorded revisions), ingress-nginx on NodePort 31746 with an external curl proof, HPA at 60% CPU scaling 2 to 5 replicas under busybox load | [day-18-helm-ingress-hpa](day-18-helm-ingress-hpa), chart and objects in [k8s](k8s) |
| 19 | Kubernetes security: least-privilege RBAC with a real service account (can-i proof yes/no/no), Pod Security taken from baseline to restricted with the chart fixed first, default-deny NetworkPolicy with a single ingress allow, secret rotated and verified by byte count | [day-19-security](day-19-security), manifests in [k8s](k8s) |
| 20 | Managed cluster + CI/CD pipeline: GitHub Actions builds the image, a Trivy gate on CRITICAL blocks the push on failure (proven by a deliberate red run), the SHA-tagged artifact deploys to a one-node AKS cluster, torn down and verified gone | [day-20-managed-cluster-cicd](day-20-managed-cluster-cicd), pipeline in [pipeline](pipeline) |
| 21 | GitOps with Argo CD: Argo installed on the lab cluster, the chart handed over (automated sync, prune on, selfHeal off by design); a commit-only replica change deployed with no kubectl or helm command, the HPA pulled it back, and Argo reported the drift instead of fighting; timed re-run of the Day 17 image-tag break; Container Apps vs AKS vs ECS comparison note | [day-21-gitops](day-21-gitops), Application manifest in [gitops](gitops) |

The week's working folders: [docker](docker) has the Day 15
Dockerfile, the app snapshot it builds, and both Trivy scan summaries;
[k8s](k8s) has the Day 16 manifests, the `lab-app` Helm chart, `ingress.yaml`,
`hpa.yaml`, `rbac.yaml`, and `network-policy.yaml`; [gitops](gitops) has the Argo CD Application manifest that manages the chart from Day 21 on. The cluster's one Secret exists only in the cluster, by
design; nothing secret-shaped is in this repo.
