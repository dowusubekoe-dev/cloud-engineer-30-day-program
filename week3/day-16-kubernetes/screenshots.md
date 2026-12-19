# Day 16 screenshots - Cluster baseline and lab-app rollout evidence

This day's proof is operational: cluster state, a rollout, service endpoints, and an in-cluster HTTP response. No portal shots apply. The terminal screenshots Derek captured during the session are filed in `screenshots/`:

- `screenshots/01-vagrant-status-kubeconfig-nodes.png` - `vagrant status` from the lab's new home (all three machines running), the kubeconfig pull into `~/.kube/config-lab`, and `kubectl get nodes` showing all three nodes Ready on v1.35.9.
- `screenshots/02-metrics-server-install.png` - metrics-server apply, the `--kubelet-insecure-tls` patch, and the completed rollout. The `kubectl top nodes` in this frame still shows "Metrics API not available"; that was first-scrape lag, and the same command returned full per-node CPU and memory moments later (recorded in the command log).
- `screenshots/03-lab-app-rollout-pods.png` - Deployment and Service applied, "deployment lab-app successfully rolled out", and `kubectl -n lab get pods -o wide` showing 2 pods 1/1 Running, 0 restarts, one on each worker.

Also on record in the command log: the Service endpoints listing both pod IPs on port 8000, and the in-cluster curl to `http://lab-app/health` returning {"status":"healthy","service":"crewsite-smartlead","version":"0.1.0"}.

Filed manifests in `week3/k8s/`: configmap.yaml, deployment.yaml, service.yaml. The lab-app-secret exists only in the cluster by design and appears in no file.
