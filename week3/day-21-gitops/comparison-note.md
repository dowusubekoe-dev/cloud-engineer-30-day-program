# Container Apps vs AKS vs ECS: comparison note

Framing, from my own record only: Container Apps and AKS from this program
(Weeks 2 and 3), ECS from the PetClinic bootcamp project (CloudAdvisory Oy,
2026).

## The one-line version

Container Apps is a platform that runs containers for you. AKS is Kubernetes
where Azure runs the control plane and you run everything else. ECS is AWS's
own container orchestrator, Kubernetes-shaped in purpose but not Kubernetes.

## What I actually ran

Azure Container Apps (Week 2): the SmartLead FastAPI app, deployed with
Terraform, with managed PostgreSQL and Redis behind it. No cluster, no nodes,
no YAML for pods. Scaling, revisions, and ingress are platform features you
configure, not objects you manage. When it broke, I debugged the app and the
platform settings, not a scheduler.

AKS (Day 20): one node, Kubernetes 1.36, the same Helm chart from my lab
cluster installed unchanged. That portability is the point of Kubernetes, and
so is the bill for it: namespaces, the Secret created in-cluster before the
install, resource requests, probes, RBAC, NetworkPolicy, and upgrades are all
mine to own. Azure ran the control plane; everything inside the cluster was
my job, exactly as it is on the lab.

ECS (PetClinic bootcamp project): task definitions and services instead of
Deployments, Fargate instead of nodes I manage. It solves the same problem as
Kubernetes with AWS-native objects, which means the skills transfer in
concept (desired count, health checks, rolling deploys) but the manifests
and tooling do not.

## Where each one earns its place

- Container Apps: a small team shipping HTTP services and jobs on Azure that
  does not need the Kubernetes API. Fastest path from image to running app,
  least operational surface, and the platform's opinions are the price.
- AKS: when you need Kubernetes itself: Helm charts, GitOps with Argo CD,
  custom controllers, fine-grained RBAC and NetworkPolicy, or portability
  across clouds. You pay for that control with operational ownership.
- ECS: the AWS-native equivalent decision. If the estate is AWS and the team
  does not need Kubernetes, ECS with Fargate removes node management without
  leaving the AWS tooling and IAM model.

## The honest trade

Week 3 made the cost of Kubernetes concrete: seven days to run one small app
properly, most of it on the platform around the app, not the app. Container
Apps hid nearly all of that in Week 2. The reason to still learn Kubernetes
is that the control is real when you need it, and Day 21 showed why teams
want it: a git commit as the deploy, drift reported instead of fought, and
one owner per object. The skill is knowing which layer of the stack your
problem actually lives in, and not buying a cluster to run a container.
