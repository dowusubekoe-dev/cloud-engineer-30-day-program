# Day 16 notes - Kubernetes core objects (2026-12-19)

Goal: take the image from Day 15 and run it properly on my 3-node kubeadm lab: namespace, ConfigMap, Secret, a Deployment with resource limits and health probes, and a Service in front of it.

The morning had a detour first. The lab itself had moved into `01-cloud-computing_devops/projects/kubernetes-lab/` earlier today, and `vagrant up` then failed on the third node: VirtualBox could not commit the RAM because the Windows pagefile was capped at 2 GB on a 32 GB host. That is fixed durably now (fixed 16 GB pagefile, commit limit 47.9 GB) and written up as issues entry 1. With the host healthy, all three VMs booted together and the cluster I built 44 days ago was simply there: 3 nodes Ready, Kubernetes v1.35.9.

What I did:

- Kubeconfig hygiene: my WSL `~/.kube/config` still pointed at an old EKS cluster. I pulled the lab's kubeconfig from the control plane into `~/.kube/config-lab` and scoped the session with KUBECONFIG, leaving the EKS config untouched. Issues entry 2.
- Installed metrics-server, with the `--kubelet-insecure-tls` patch a kubeadm lab needs, so `kubectl top` works for nodes and pods. Day 18's HPA depends on this; doing it today means Day 18 starts on the chart, not on plumbing.
- Namespace `lab` for the day's work.
- ConfigMap `lab-app-config` from a file (`configmap.yaml` in `week3/k8s/`): APP_ENV and LOG_LEVEL, non-sensitive settings only.
- Secret `lab-app-secret` created imperatively in the cluster with a placeholder DATABASE_URL. It exists only in the cluster; nothing secret-shaped is in git, by design.
- Deployment `lab-app` (`deployment.yaml`): 2 replicas of `dbekoe1/lab-app:1.0.0`, envFrom the ConfigMap and Secret, requests 100m CPU / 128Mi memory, limits 500m / 512Mi, readiness and liveness probes on `/health` port 8000.
- Service `lab-app` (`service.yaml`): ClusterIP, port 80 to targetPort 8000.

Proof it works, not just applied:

- Rollout completed with both pods 1/1 Running, zero restarts, one pod on each worker.
- The Service endpoints list both pod IPs on port 8000.
- A throwaway curl pod inside the cluster called `http://lab-app/health` through the Service and got the healthy JSON back.
- The pods idle at about 3m CPU and 70-84Mi memory each, comfortably inside their requests.

Decisions worth keeping:

- The image reference is `dbekoe1/lab-app:1.0.0`. Day 15's namespace lesson applied before it could become a Day 16 ImagePullBackOff.
- The image is public on Hub, so the cluster needs no imagePullSecret. If it ever goes private, that changes, and the Secret pattern from today is where the pull secret would live.
- The app starts cleanly with a placeholder DATABASE_URL because its database engine connects lazily and `/health` does not touch the database. The lab deployment is honest about what it proves: packaging, config, probes, and service routing. It does not claim a working database path; that proof lives in the Azure deployment from Week 2.
