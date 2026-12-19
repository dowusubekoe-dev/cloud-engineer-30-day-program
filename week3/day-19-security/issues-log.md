# Day 19 issues log (2026-12-19)

## 1. can-i answered no/no/no because the manifest had never applied

- Symptom: after "applying" rbac.yaml, all three can-i proofs returned no, including the list pods check that should be yes.
- Detection: the apply line itself had failed: `error: the path "week3/k8s/rbac.yaml" does not exist`. The terminal was in the home directory, not the course repo, so the relative path resolved nowhere.
- Troubleshooting: read the apply error before the can-i results; confirmed the file existed at the repo path and that `kubectl -n lab get serviceaccount` showed no lab-reader, so the identity had never been created.
- Root cause: wrong working directory for a relative path. The can-i answers were accurate for a nonexistent identity, which gets nothing.
- Resolution: cd to the repo root, apply again (all three objects created), re-ran the proofs: yes, no, no.
- Prevention: verify the object exists (`kubectl get sa`) before trusting can-i answers; a proof about an identity that was never created is hollow in either direction.
- Status: resolved.
- STAR: no
