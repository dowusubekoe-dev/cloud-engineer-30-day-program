# Cloud Engineer 30-Day Program

A 30-day, build-first program to revisit and prove senior-level cloud engineering skills across AWS, Azure, infrastructure as code, and Kubernetes. Every day produces working infrastructure, the exact commands and scripts that built it, documented evidence, and a spoken interview drill. No tutorials that end in nothing: if it is in this repo, it was built and verified.

**The full step-by-step guide for all 30 days is [guide/program-guide.md](guide/program-guide.md).**

## How each day works

1. **Build** the day's piece of the architecture from the guide's exact commands.
2. **Verify** the resulting state live (resources, settings, health), never just the command output.
3. **Prove it**: notes, policies, scripts, and AWS Console screenshots filed in the day's folder.
4. **Drill**: a word-for-word spoken script for the interview question the day answers. The drill scripts are personal and are kept privately; they are not published in this repo.

## Week 1: one AWS reference architecture, built day by day

A three-tier VPC (10.20.0.0/16) across two availability zones, built to production patterns on a $10/month budget guard: IAM least privilege, private app and data tiers, an ALB fronting an Auto Scaling group, and RDS Multi-AZ with failover and restore tests.

| Day | Build | Status |
|---|---|---|
| 1 | IAM deep refresh: hand-written policies, permission boundary and SCP templates, budget alert | Complete, evidence in [week1/day-01-iam](week1/day-01-iam) |
| 2 | VPC networking: 6 subnets, per-tier routing, NAT, chained security groups, S3 endpoint, flow logs | Complete, evidence in [week1/day-02-network](week1/day-02-network) |
| 3 | Compute and storage: launch template, ALB + ASG, IAM roles with no stored keys, private versioned S3 | Complete, evidence in [week1/day-03-compute](week1/day-03-compute) |
| 4 | RDS and data: Multi-AZ PostgreSQL, read replica, failover and snapshot-restore tests, restore runbook | Complete, evidence in [week1/day-04-data](week1/day-04-data) |
| 5 | Security and compliance: GuardDuty, Config, Security Hub, a deliberate misconfiguration caught and fixed | Complete, evidence in [week1/day-05-security](week1/day-05-security) |
| 6 | Terraform rebuild of the week's architecture, with a drift drill | Complete, evidence in [week1/day-06-terraform](week1/day-06-terraform) |
| 7 | HA, cost review, and the Week 1 architecture defence | Complete, recorded in the [program guide](guide/program-guide.md) |

![lab-vpc detail](week1/day-02-network/screenshots/01-vpc-detail.png)
*The Week 1 VPC: lab-vpc, 10.20.0.0/16, six subnets across two AZs.*

![ALB w1-alb](week1/day-03-compute/screenshots/04-alb-details.png)
*w1-alb, the application load balancer in front of the app tier.*

![Target health](week1/day-03-compute/screenshots/05-target-health.png)
*Both app targets healthy behind the ALB, one per AZ.*


## Week 2: Azure and IaC, building toward a real app

Terraform on Azure from refresh to a deployed application: the SmartLead app carried from a landing zone and network through Container Apps to managed identity, Key Vault secrets, a managed PostgreSQL and Redis data layer, an OIDC CI/CD pipeline, and a load test that found and fixed a real performance bug. Detail and evidence in the [Week 2 guide](week2/README.md); the build itself lives in the smartlead-on-azure repo. Week 2 completed 2026-12-16.

| Day | Build | Status |
|---|---|---|
| 8 | Azure refresh + Terraform on Azure | Complete (2026-11-27), detail in the [Week 2 guide](week2/README.md) |
| 9 | Network first: VNet, subnets, NSGs, Private DNS | Complete (2026-11-30), detail in the [Week 2 guide](week2/README.md) |
| 10 | SmartLead onto Container Apps | Complete (2026-12-01), detail in the [Week 2 guide](week2/README.md) |
| 11 | Identity and secrets, the Azure way: managed identity, Key Vault, Azure Policy | Complete (2026-12-03), detail in the [Week 2 guide](week2/README.md) |
| 12 | A real data layer: PostgreSQL + Redis | Complete (2026-12-07), detail in the [Week 2 guide](week2/README.md) |
| 13 | Pipeline and scale rules: Redis private endpoint, GitHub Actions OIDC deploy pipeline | Complete (2026-12-08), detail in the [Week 2 guide](week2/README.md) |
| 14 | Load test, break it, Week 2 checkpoint: k6 load test, pagination fix (p95 2,528ms to 462ms), HTTP scale rule | Complete (2026-12-16), detail in the [Week 2 guide](week2/README.md) |

## Week 3: containers and Kubernetes on a self-built lab

The SmartLead app carried onto a 3-node kubeadm cluster (VirtualBox VMs, Kubernetes v1.35.9) built and run at home: a hardened Docker image, the core Kubernetes objects, a deliberate break-and-fix troubleshooting day, the platform layer of Helm, ingress, and autoscaling, a security pass over the whole workload (RBAC, Pod Security, NetworkPolicy, secret rotation), and a GitOps handover that put Argo CD in charge of the workload's desired state. Detail and evidence in the [Week 3 index](week3/README.md).

| Day | Build | Status |
|---|---|---|
| 15 | Docker refresher: multi-stage non-root image, Trivy scan, one CRITICAL found and fixed, image published to Docker Hub | Complete (2026-12-19), evidence in [week3/day-15-docker](week3/day-15-docker) |
| 16 | Kubernetes core: namespace, ConfigMap, Secret, Deployment with limits and probes, Service, on the 3-node cluster | Complete (2026-12-19), evidence in [week3/day-16-kubernetes](week3/day-16-kubernetes) |
| 17 | Troubleshooting: three deliberate breaks (bad image tag, malformed secret value, wrong Service selector), each diagnosed from evidence and fixed | Complete (2026-12-19), evidence in [week3/day-17-troubleshooting](week3/day-17-troubleshooting) |
| 18 | Helm, ingress, autoscaling: chart handover, ingress-nginx on NodePort, HPA scaling 2 to 5 replicas under self-generated load | Complete (2026-12-19), evidence in [week3/day-18-helm-ingress-hpa](week3/day-18-helm-ingress-hpa) |
| 19 | Kubernetes security: RBAC least privilege, Pod Security restricted, default-deny NetworkPolicy, secret rotation | Complete (2026-12-19), evidence in [week3/day-19-security](week3/day-19-security) |
| 20 | Managed cluster + CI/CD pipeline: gated CI (build, Trivy CRITICAL scan, SHA-tagged push, red-run proof), AKS deploy of the exact gated artifact, verified teardown | Complete (2026-12-20), evidence in [week3/day-20-managed-cluster-cicd](week3/day-20-managed-cluster-cicd) |
| 21 | GitOps with Argo CD: the chart handed over to Argo (commit-only deploy proven, HPA drift reported not fought), timed Day 17 re-run, Week 3 review | Complete (2026-12-20), evidence in [week3/day-21-gitops](week3/day-21-gitops) |

## Week 4: the senior layer

Observability first: the SmartLead app gained structured JSON request logging and a Prometheus metrics endpoint, the lab gained a trimmed Prometheus and Grafana install with the scrape path fenced by NetworkPolicy, dashboards kept as code, and an alert rule proven firing, received, and resolved through a real notification receiver. The same session resized both workers to 2 vCPU / 2048 MB after a starved node probe-killed Argo CD's repo-server for an hour. Detail and evidence in the [Week 4 index](week4/README.md).

| Day | Build | Status |
|---|---|---|
| 22 | Observability and SLOs: JSON logging, /metrics, Prometheus and Grafana, dashboards as code, three alert rules, ntfy receiver proof, worker resize | Complete (2026-12-22), evidence in [week4/day-22-observability](week4/day-22-observability) |

## The rest of the program

- **Week 2** (Days 8-14): Azure and IaC, complete (table above).
- **Week 3** (Days 15-21): Kubernetes, containers, and CI/CD on a 3-node kubeadm lab, complete (Days 15-21, table above).
- **Week 4** (Days 22-28): the senior layer. Observability and SLOs, a timed incident simulation, system design, and support runbooks. Day 22 (observability and SLOs) is complete; the remaining days are in progress.
- **Days 29-32**: capstone, a serverless and event-driven extension, and mock interviews.

## Repository layout

- [guide/program-guide.md](guide/program-guide.md): the complete execution guide, Days 1-30, with screenshot galleries for the completed days. Amendments (the chaos-gaps and serverless plan updates) sit beside it in `guide/`.
- `week1/` (Days 1-7, AWS): one folder per day, `day-01-iam` through `day-07-checkpoint`, each holding that day's scripts, notes, and `screenshots/` evidence. [week1/README.md](week1/README.md) is the Week 1 index.
- `week2/` (Days 8-14, Azure): the [Week 2 guide](week2/README.md) tells the story day by day; the build itself lives in the separate smartlead-on-azure repo, linked from that guide.
- `week3/` (Days 15-21, Kubernetes): one folder per day plus the working files: `week3/docker/` (the Day 15 image build and Trivy reports) and `week3/k8s/` (the Day 16 manifests, the `lab-app` Helm chart, `ingress.yaml`, `hpa.yaml`, `rbac.yaml`, `network-policy.yaml`). [week3/README.md](week3/README.md) is the Week 3 index.
- `week4/` (Days 22-28): the monitoring pack as applied in `week4/observability/`, plus one folder per day. [week4/README.md](week4/README.md) is the Week 4 index.
- `setup/`: account guardrails, including the $10 monthly budget definition.
- `archive/`: the original program PDFs and the Week 1 portrait backup, kept for reference.

## Working rules visible in this repo

- Verify state, not output: a step is done when the resource checks out, not when the command exits cleanly.
- When the guide is wrong, the guide gets patched the same day, in the open. The Day 2 and Day 3 sections of the guide record exactly what the original got wrong.
- Cost is a design constraint: billable drill resources (NAT gateway, RDS) are torn down the same session, against a $10 monthly budget with an 80% alert.
- Honest scope: nothing here claims production experience it was not. Lab work is labelled lab work.

By Derek Owusu Bekoe, Cloud Engineer. Program started November 2026.
