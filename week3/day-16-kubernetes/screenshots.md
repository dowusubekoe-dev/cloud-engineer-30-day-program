# Day 16 screenshots - Cluster baseline and lab-app rollout evidence

This day's proof is operational: cluster state, a rollout, service endpoints, and an in-cluster HTTP response. No portal shots apply.

- Terminal record, `vagrant status` from the lab's new home: all three machines running (virtualbox).
- Terminal record, `kubectl get nodes` with the lab kubeconfig: k8s-control-plane, k8s-worker-1, k8s-worker-2, all Ready, v1.35.9.
- Terminal record, `kubectl top nodes` after the metrics-server install: per-node CPU and memory reporting for all three nodes.
- Terminal record, deployment rollout: "deployment lab-app successfully rolled out", followed by `kubectl -n lab get pods -o wide` showing 2 pods 1/1 Running, 0 restarts, one on each worker.
- Terminal record, in-cluster curl through the Service: `http://lab-app/health` returned {"status":"healthy","service":"crewsite-smartlead","version":"0.1.0"}.
- Filed manifests in `week3/k8s/`: configmap.yaml, deployment.yaml, service.yaml. The lab-app-secret exists only in the cluster by design and appears in no file.
