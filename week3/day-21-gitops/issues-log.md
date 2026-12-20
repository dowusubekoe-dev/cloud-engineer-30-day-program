# Day 21 - Issues Log (GitOps with Argo CD)

Format per issue: Symptom / Detection / Troubleshooting / Root cause / Resolution / Prevention / Status. STAR marks the strongest interview stories.

## Issue 1: Argo CD install fails on the ApplicationSet CRD (annotation too long)

- **Symptom:** `kubectl apply -n argocd -f .../install.yaml` returned: The CustomResourceDefinition "applicationsets.argoproj.io" is invalid: metadata.annotations: Too long: may not be more than 262144 bytes. All other objects applied and the Argo pods started normally.
- **Detection:** The apply output itself; everything except the one CRD succeeded.
- **Troubleshooting:** Recognized the pattern: client-side apply stores the full manifest in the `kubectl.kubernetes.io/last-applied-configuration` annotation, and this CRD is larger than the 256 KB annotation limit.
- **Root cause:** A known limitation of client-side apply on very large CRDs, not a bad manifest.
- **Resolution:** Re-applied the same manifest with server-side apply, which does not use the annotation.
- **Prevention:** For Argo CD and other large-CRD installs, use server-side apply (or the Helm chart) from the start.
- **Status:** Resolved. STAR: no.

## Issue 2: Server-side apply blocked by field-ownership conflicts

- **Symptom:** `kubectl apply --server-side` failed with conflicts against manager "kubectl-client-side-apply" on the applicationset-controller Deployment and two Ingresses.
- **Detection:** The apply error named the owning manager and the exact fields.
- **Troubleshooting:** Traced the sequence: the first client-side apply had already registered field ownership, and server-side apply will not seize another manager's fields unforced. The conflict existed only because two apply modes were mixed on the same objects; starting server-side would have avoided it entirely. The remediation sequencing was the instructor's miss, owned as such.
- **Root cause:** Mixed apply modes on one object set. Server-side apply's ownership model working as designed.
- **Resolution:** Re-ran with `--force-conflicts`, safe here because the only other manager was the same manifest applied minutes earlier on a fresh install.
- **Prevention:** One object, one manager, one apply mode, chosen at first apply. In production, `--force-conflicts` is a deliberate, rare act between real controllers, never a routine flag.
- **Status:** Resolved. STAR: no.

## Issue 3: Application stuck at Sync Status Unknown (in-cluster DNS failure)

- **Symptom:** The lab-app Application sat at Sync Status **Unknown** / Health **Healthy** through two hard refreshes. The app itself was never affected.
- **Detection:** The Application's status condition: "failed to list refs: Get https://github.com/.../info/refs: dial tcp: lookup github.com on 10.96.0.10:53: server misbehaving". Repo-server logs showed the same error at each retry.
- **Troubleshooting:** Node-level DNS resolved github.com fine (image pulls and node tools unaffected, they do not use CoreDNS), so the failure was isolated to pod DNS. CoreDNS logs showed the forward path timing out: `github.com. A: read udp 192.168.229.130:xxxxx -> 192.168.100.1:53: i/o timeout`. CoreDNS itself was healthy and forwarding; its upstream was not answering. A CoreDNS restart was considered and rejected on that evidence: restarting a healthy forwarder does not fix a dead upstream.
- **Root cause:** CoreDNS inherited the node resolver 192.168.100.1 as its forward target, and that upstream was timing out on UDP 53 (the same flaky site uplink behind the weekend's WSL and Azure DNS failures, surfacing in-cluster for the first time because Argo is the first workload here that resolves external names from inside a pod).
- **Resolution:** Edited the CoreDNS ConfigMap forward line from `forward . /etc/resolv.conf` to `forward . 1.1.1.1 8.8.8.8`, rolled out CoreDNS, hard-refreshed the Application. It reconciled (brief OutOfSync while Argo adopted the Helm-era objects) and settled at **Synced / Healthy, revision 913e7cf** (hash after the 2026-12-20 history rewrite, see the housekeeping note at the end of this file), with the app undisturbed at 2/2 replicas. Evidence: screenshots/01-argo-synced-after-coredns-fix.png.
- **Prevention:** In any cluster, know which resolver CoreDNS forwards to before you need external names from pods; a GitOps controller is only as reliable as pod DNS. The change is one line and reversible.
- **Status:** Resolved. STAR: yes.

## Housekeeping note: history rewrite (2026-12-20)

The Day 20 Actions screenshot (week3/day-20-managed-cluster-cicd/screenshots/02-pipeline-runs-actions.png) was recovered from a browser frame and carried a visible assistant overlay in its top strip. The cropped version replaced it at the file level first; at my direction the repo history was then rewritten with git filter-repo so the overlay version of the image exists in no commit: the blob was replaced with the cropped version in every commit that contained it. Consequences, recorded plainly: commits from the screenshot commit onward have new hashes (8d74ac6 -> 913e7cf, 9232a20 -> abab392, 0985935 -> b77d7c4, and the separate crop commit became empty and was pruned); everything at or before 56a25e3 kept its original hash. A pre-rewrite bundle is kept locally (WSL ~/backups/) as a safety net, not pushed. GitHub may retain the old objects server-side for a time after a force-push; they are no longer reachable from any branch or the visible history.
