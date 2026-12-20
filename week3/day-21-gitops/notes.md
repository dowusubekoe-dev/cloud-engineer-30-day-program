# Day 21 - GitOps with Argo CD, and the Week 3 review

## What I built

Argo CD v3.6.7 installed on the lab cluster, and the `lab-app` Helm chart
handed over to it. The Application (`week3/gitops/application.yaml`) points
Argo at the chart in this repo, destination namespace `lab`, with automated
sync and prune on. From this day forward the app deploys from git commits,
not from `helm` commands.

One design decision matters more than the rest: **selfHeal is off, on
purpose.** The HPA from Day 18 also writes the Deployment's replica count.
Two controllers reverting each other's changes to the same field is a loop,
not a safety net, so Argo is configured to report drift instead of fighting
it. The sync test below proved that was the right call, live.

Scope, stated in the manifest's own comments: Argo manages only the chart's
objects (Deployment, Service, ConfigMap). The HPA, Ingress, RBAC,
NetworkPolicy, and the Secret stay outside GitOps.

## Install notes

Installed from the official `stable` manifest, which resolved to v3.6.7;
that version is the pinned-in-fact record for this cluster. Two apply-mode
lessons and one infrastructure failure came with the install; all three are
in issues-log.md. The short version: large CRDs need server-side apply,
field ownership is a real contract (one object, one manager, one apply
mode), and the Application sat at Sync Unknown for its first minutes
because pod DNS was broken upstream of CoreDNS. The fix was one line in
the CoreDNS ConfigMap (forward to 1.1.1.1 and 8.8.8.8 instead of an
unanswering inherited resolver). A GitOps controller is only as reliable
as the DNS its pods resolve through.

Once DNS worked, adoption was uneventful in the best way: brief OutOfSync
while Argo reconciled the Helm-era metadata, then Synced and Healthy with
the app undisturbed at 2/2 replicas on the same pods.

## The commit-only sync test

The point of GitOps, proven end to end:

1. Commit `abab392` changed one line, `replicaCount: 2` to `3` in
   values.yaml. No kubectl, no helm. Argo detected the new revision,
   synced, and the Deployment went to 3. Its operation record reads
   "successfully synced (all tasks run)".
2. The HPA then did its own job: with the app idle, its event log shows
   `SuccessfulRescale: New size: 2; reason: All metrics below target`.
   It pulled the Deployment back to 2 within minutes.
3. End state: git said 3, the cluster ran 2, and Argo showed **OutOfSync
   and stayed there**. It reported the disagreement instead of reverting
   the HPA, exactly as configured.
4. Commit `b77d7c4` set replicaCount back to 2, Argo synced, and git,
   Argo, and the HPA agree again at Synced / Healthy.

The production lesson is sharper than "GitOps works": **when an HPA owns
replicas, the desired-state file should not state a replica count at
all**, or the GitOps controller needs an ignoreDifferences rule for that
field. Two owners for one field is the anti-pattern; today it produced a
visible stalemate instead of an invisible fight only because selfHeal was
off.

## Timed re-run: Day 17 break 1, cold

I repeated Day 17's first break with no warmup: `kubectl set image` to
the nonexistent tag `dbekoe1/lab-app:9.9.9`. The new ReplicaSet's pods
churned while the old pods kept serving (the rolling update never took a
healthy pod down for an unproven replacement). Diagnosis from the pod
events, fix applied, Deployment back on `1.0.0` and healthy in about
three minutes, end to end. On Day 17 the same failure was a first
encounter that I worked through event by event; today it was pattern
recognition.

The GitOps wrinkle behaved as designed: Argo flagged the out-of-band
change as drift and did not revert it. Its last sync operation predates
the break, which is the proof. With selfHeal off, the human stays the
authority for exceptions; git stays the authority for intent.

## Comparison note

`comparison-note.md` in this folder records Container Apps vs AKS vs ECS
from what I have actually run: Container Apps and AKS in this program,
ECS in the PetClinic bootcamp project. The one-line version: Container
Apps runs containers for you, AKS is Kubernetes with the operational bill
attached, and ECS is the same problem solved with AWS-native objects.

## Week 3 review

Seven days, one small app, and almost none of the work was the app:
a hardened image and a vulnerability gate (15), the core objects (16),
three ways a workload breaks and how to read each one (17), the platform
layer of Helm, ingress, and autoscaling (18), the security pass (19),
the same artifact through a gated pipeline onto a managed cluster (20),
and deployment itself handed to git (21).

What the week proved, in evidence rather than claims: every layer can be
broken, read, and fixed from its own signals; the pipeline refuses to
ship a known CRITICAL; a chart written once ran unchanged on a home
kubeadm cluster and on AKS; and the cluster now takes its desired state
from this repository. The honest cost is also the lesson: running one
small app properly took a week of platform work around it, which is
exactly the trade the comparison note weighs against Container Apps.

Week 3 closes here. Week 4 is the senior layer: observability and SLOs,
a timed incident simulation, system design, and support runbooks.
