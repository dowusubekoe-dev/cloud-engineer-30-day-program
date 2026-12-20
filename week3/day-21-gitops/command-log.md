# Day 21 - Command Log (GitOps with Argo CD)

All cluster commands run from the repo root with
`export KUBECONFIG=~/.kube/config-lab`.

## Install Argo CD

```bash
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
# -> applicationsets CRD rejected: annotation too long (issues-log #1)
kubectl apply --server-side -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
# -> field-ownership conflicts against kubectl-client-side-apply (issues-log #2)
kubectl apply --server-side --force-conflicts -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl -n argocd get pods   # all 7 Running 1/1; server image quay.io/argoproj/argocd:v3.6.7
```

## Apply the Application

```bash
kubectl apply -f week3/gitops/application.yaml
kubectl -n argocd get applications -w
# -> lab-app Unknown / Healthy, held there across two hard refreshes
kubectl -n argocd annotate application lab-app argocd.argoproj.io/refresh=hard --overwrite
# Diagnosis (issues-log #3): Application condition showed DNS failure on
# github.com via 10.96.0.10; CoreDNS logs showed forwards to the inherited
# upstream 192.168.100.1 timing out on UDP 53, while node DNS answered.
kubectl -n kube-system edit configmap coredns   # forward . /etc/resolv.conf -> forward . 1.1.1.1 8.8.8.8
kubectl -n kube-system rollout restart deployment coredns
kubectl -n kube-system rollout status deployment coredns
kubectl -n argocd annotate application lab-app argocd.argoproj.io/refresh=hard --overwrite
kubectl -n argocd get applications -w
# -> Unknown -> OutOfSync (adoption) -> Synced / Healthy, app pods untouched
```

## Commit-only sync test

```bash
sed -i 's/^replicaCount: 2/replicaCount: 3/' week3/k8s/lab-app/values.yaml
git add week3/k8s/lab-app/values.yaml
git commit -m "Day 21: replicaCount 2 to 3, GitOps sync test"   # abab392 after the history rewrite
git push
kubectl -n argocd get applications -w
# -> Argo synced the new revision; Deployment went to 3 replicas with no
#    kubectl or helm deploy command. Operation state: Succeeded,
#    "successfully synced (all tasks run)".
kubectl -n lab describe hpa lab-app
# -> SuccessfulRescale: New size: 2; reason: All metrics below target
#    (the HPA reclaimed the replica field; Argo settled at OutOfSync,
#     selfHeal off, and did not fight it)
sed -i 's/^replicaCount: 3/replicaCount: 2/' week3/k8s/lab-app/values.yaml
git add week3/k8s/lab-app/values.yaml
git commit -m "Day 21: replicaCount back to 2, GitOps test closed"   # b77d7c4 after the rewrite
git push
kubectl -n argocd get applications -w   # -> Synced / Healthy
```

## Timed re-run of Day 17 break 1

```bash
kubectl -n lab set image deploy/lab-app lab-app=dbekoe1/lab-app:9.9.9
kubectl -n lab get pods -w
# -> new ReplicaSet pods churn (pull failure on the nonexistent tag);
#    old pods keep serving throughout
kubectl -n lab describe pod <new pod>   # events: failed to pull 9.9.9, not found
# Fix applied by the operator (image set back to dbekoe1/lab-app:1.0.0);
# Deployment healthy again in about 3 minutes end to end.
# Argo's last sync operation predates the break: it flagged the drift
# (OutOfSync) and did not revert it. selfHeal off, working as designed.
```

## Verification (independent checks)

```bash
kubectl -n argocd get application lab-app -o jsonpath='{.status.sync.status} {.status.health.status} {.status.sync.revision}'
# -> Synced Healthy b77d7c4... (rolls forward on later doc-only commits)
kubectl -n lab get deploy lab-app   # 2/2, image dbekoe1/lab-app:1.0.0
```
