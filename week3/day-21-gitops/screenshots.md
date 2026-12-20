# Day 21 - Screenshots

- `screenshots/01-argo-synced-after-coredns-fix.png` - the CoreDNS rollout
  completing, the hard refresh, and the Application watch walking
  Unknown -> OutOfSync -> Synced / Healthy once pod DNS could resolve
  github.com again (issues-log #3).
- `screenshots/02-gitops-sync-test-closed.png` - the restore commit
  (replicaCount back to 2) pushed with gitleaks clean, and the watch
  settling at Synced / Healthy after the HPA stalemate.

The sync test's middle act (Argo's sync to 3 replicas, then the HPA's
SuccessfulRescale back to 2) is recorded with its operation state and
HPA event text in notes.md and command-log.md.
