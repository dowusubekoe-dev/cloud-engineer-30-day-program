# Day 16 command log - Kubernetes core objects (2026-12-19)

The commands that matter, in the order they ran, with outcomes.
No secret values ever: credentials are referenced by where they live.

```bash
# Boot the lab from its new home (failed on the third node)
cd ~/my-workspace/01-cloud-computing_devops/projects/kubernetes-lab
vagrant status
vagrant up
```

Result: control plane and worker-1 running; worker-2 failed with VERR_UNRESOLVED_ERROR. VBox.log for worker-2 showed error 1455 (Windows commit limit). Issues log entry 1.

```powershell
# Elevated PowerShell on the Windows host: fix the pagefile ceiling
Get-CimInstance -ClassName Win32_PageFileSetting | Set-CimInstance -Property @{ InitialSize = 16384; MaximumSize = 16384 }
```

Result: setting stored 16384/16384 (read back and confirmed). Windows rebooted. After the reboot the pagefile allocated 16,384 MB and the commit limit read 47.9 GB with 21 GB committed.

```bash
# Boot the whole lab fresh, pull the lab kubeconfig, baseline the cluster
vagrant up
vagrant ssh k8s-control-plane -c 'cat ~/.kube/config' > ~/.kube/config-lab
export KUBECONFIG=~/.kube/config-lab
kubectl get nodes
```

Result: all three VMs running. The pre-existing ~/.kube/config pointed at a stale EKS cluster, so the lab config lives in its own file (issues log entry 2). Nodes: k8s-control-plane, k8s-worker-1, k8s-worker-2, all Ready, v1.35.9.

```bash
# Install metrics-server (Day 18's HPA needs it), with the kubeadm-lab TLS patch
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
kubectl -n kube-system patch deployment metrics-server --type=json -p='[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]'
kubectl -n kube-system rollout status deployment/metrics-server
kubectl top nodes
```

Result: rolled out; after the first scrape interval, kubectl top nodes reports real CPU and memory for all three nodes.

```bash
# Namespace, ConfigMap from file, Secret in-cluster only (run in week3/k8s/)
kubectl create namespace lab
kubectl apply -f configmap.yaml
kubectl -n lab create secret generic lab-app-secret --from-literal=DATABASE_URL='postgresql://lab:labpass@localhost:5432/labdb'
kubectl -n lab get configmap,secret
```

Result: ConfigMap lab-app-config (APP_ENV, LOG_LEVEL) applied from the repo file. The Secret exists only in the cluster; the literal above is a placeholder pointing at no real database and is the pattern, not a credential.

```bash
# Deploy the app and put a Service in front of it
kubectl apply -f deployment.yaml -f service.yaml
kubectl -n lab rollout status deployment/lab-app
kubectl -n lab get pods -o wide
kubectl -n lab get svc,endpoints lab-app
```

Result: deployment rolled out; 2 pods 1/1 Running, 0 restarts, one per worker; Service ClusterIP 10.97.157.138 port 80, endpoints both pod IPs on 8000.

```bash
# Prove the Service path from inside the cluster
kubectl -n lab run curl-test --image=curlimages/curl --rm -i --restart=Never -- curl -s http://lab-app/health
```

Result: {"status":"healthy","service":"crewsite-smartlead","version":"0.1.0"} returned through the Service; the throwaway pod deleted itself. Pods idle at about 3m CPU and 70-84Mi memory each (kubectl top pods).
