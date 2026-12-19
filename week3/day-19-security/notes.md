# Day 19 notes - Kubernetes security: RBAC, policies, secrets (2026-12-19)

Goal: least privilege inside the cluster, in the same pattern as Day 1 (IAM) and Day 11 (Key Vault RBAC): every identity and every network path gets only what it needs, and each control is proven, not assumed.

## Audit first

Three checks before changing anything:

- The kubeconfig `~/.kube/config-lab` is mode 600. The Day 18 fix held. A kubeconfig is a cluster-admin credential, so its file permissions are a real control, not housekeeping.
- The CNI is Calico (4 pods in kube-system). This decides whether a NetworkPolicy is a control or a decoration: the API server accepts a policy object regardless, but only an enforcing CNI (Calico, Cilium) acts on it.
- The `lab` namespace held only the `default` service account, and the only cluster role bindings were Calico's own plus cluster-admin, all 44 days old. Nothing unexpected had been granted to anyone. The HPA had also finished its Day 18 scale-down on its own: 2 replicas.

## RBAC: the identity has to exist

`week3/k8s/rbac.yaml` defines three objects: the `lab-reader` ServiceAccount itself (with `automountServiceAccountToken: false`, so no pod ever carries its token by accident), a Role granting get/list/watch on pods and services in `lab` only, and the RoleBinding. The ServiceAccount is in the file on purpose: a binding to an identity that does not exist still answers `kubectl auth can-i` checks, which would make the proof hollow.

Proof, three answers that say everything:

- `can-i list pods` as lab-reader in lab: **yes**
- `can-i delete pods` as lab-reader in lab: **no**
- `can-i list secrets` as lab-reader in kube-system: **no**

## Pod Security: warn, fix, then enforce

The namespace was labelled enforce=baseline with warn and audit at restricted, and a server dry-run of the chart named exactly what restricted would reject: `allowPrivilegeEscalation` not false, capabilities not dropped, `runAsNonRoot` undeclared, and no seccomp profile. The Day 15 image already runs non-root, but Pod Security judges the pod spec, not the image, and the spec declared none of it.

The fix went into the Helm chart, because Helm owns this workload now and a kubectl patch would be overwritten by the next upgrade: pod-level `runAsNonRoot`, `runAsUser: 1000`, seccomp `RuntimeDefault`, and `automountServiceAccountToken: false`; container-level `allowPrivilegeEscalation: false` and drop ALL capabilities. After `helm upgrade` (revision 4) the same dry-run came back with no PodSecurity warning at all, and only then was enforce flipped to restricted.

Proof it bites: a deliberately privileged test pod was rejected at admission with a Forbidden error naming all five violations. The app pods were untouched, because they already complied. Sequence is the lesson: enforcing restricted before the chart fix would have blocked every replacement pod and looked like a mysterious stall.

## NetworkPolicy: default-deny, one allow

`week3/k8s/network-policy.yaml` holds two policies: default-deny on all ingress into `lab`, and a single allow, from pods in the ingress-nginx namespace to pods labelled `app: lab-app` on port 8000. Egress is deliberately untouched: a default-deny egress would also need an explicit DNS allow, which is a separate lesson.

Proof in three beats, baseline first:

- Before the policy, an in-cluster curl from a test pod returned the healthy JSON.
- After applying, the identical curl timed out with no response. That failure is the policy working: the test pod is not the ingress controller, so Calico drops its traffic.
- The external path through the ingress (NodePort 31746, Host header) still returned healthy. Real users are unaffected; everything else is denied.

## Secret rotation

The Day 16 secret value was created imperatively and never written to any file in Git, so there is no history to scrub, and the notes say so plainly instead of staging a cleanup that is not needed. The value was rotated in-cluster with a dry-run create piped to apply, then verified by byte count alone: 45 bytes before, 57 after, without the value ever being printed (the same byte-size tell that quietly exposed Day 17's second break). A rollout restart followed, because `envFrom` values are read at pod start and running pods keep the old value until replaced. Health stayed green throughout, as expected from Day 17's finding that the app connects lazily.

## End state

Namespace `lab`: Pod Security enforce/warn/audit all at restricted; `lab-reader` RBAC in place; default-deny plus ingress-only NetworkPolicy enforcing under Calico; Helm release lab-app at revision 4 with a restricted-clean chart; secret rotated; HPA and ingress untouched; 2 replicas healthy.
