# Day 19 command log (2026-12-19)

Audit:
- `ls -l ~/.kube/config-lab` -> 600 (Day 18 chmod held)
- `kubectl -n kube-system get pods | grep -ci calico` -> 4 (Calico enforces NetworkPolicy)
- `kubectl -n lab get serviceaccount` -> only `default`
- `kubectl -n lab get pods` -> 2 replicas (HPA scale-down from Day 18 completed on its own)

RBAC:
- `kubectl apply -f week3/k8s/rbac.yaml` -> serviceaccount/lab-reader, role/lab-reader, rolebinding/lab-reader-binding created
- `kubectl auth can-i list pods --as=system:serviceaccount:lab:lab-reader -n lab` -> yes
- `kubectl auth can-i delete pods --as=system:serviceaccount:lab:lab-reader -n lab` -> no
- `kubectl auth can-i list secrets --as=system:serviceaccount:lab:lab-reader -n kube-system` -> no

Pod Security:
- `kubectl label ns lab pod-security.kubernetes.io/enforce=baseline .../warn=restricted .../audit=restricted`
- `helm template lab-app week3/k8s/lab-app -n lab | kubectl apply --dry-run=server -f -` -> Warning: would violate PodSecurity "restricted:latest": allowPrivilegeEscalation, capabilities, runAsNonRoot, seccompProfile
- Chart template updated with pod and container securityContext + automountServiceAccountToken: false; `helm lint` passed
- `helm upgrade lab-app week3/k8s/lab-app -n lab` -> revision 4, rollout clean
- Same dry-run repeated -> no PodSecurity warning
- `kubectl label ns lab pod-security.kubernetes.io/enforce=restricted --overwrite`
- `kubectl run bad-pod --image=nginx --privileged -n lab` -> Error from server (Forbidden): violates PodSecurity "restricted:latest" (all five violations named)

NetworkPolicy:
- Baseline: `kubectl run netpol-test --image=curlimages/curl --restart=Never --rm -it -- curl -s -m 5 http://lab-app.lab.svc.cluster.local/health` -> healthy JSON
- `kubectl apply -f week3/k8s/network-policy.yaml` -> default-deny-ingress, allow-from-ingress created
- Same curl repeated -> timed out, no response (dropped by Calico)
- `curl -H "Host: lab-app.local" http://172.16.10.3:31746/health` -> healthy JSON (ingress path unaffected)

Secret rotation:
- `kubectl -n lab create secret generic lab-app-secret --from-literal=DATABASE_URL='<rotated placeholder>' --dry-run=client -o yaml | kubectl apply -f -`
- Byte check without printing the value: `kubectl -n lab get secret lab-app-secret -o jsonpath='{.data.DATABASE_URL}' | base64 -d | wc -c` -> 57 (was 45)
- `kubectl -n lab rollout restart deployment/lab-app` -> rolled out; external health check stayed green
