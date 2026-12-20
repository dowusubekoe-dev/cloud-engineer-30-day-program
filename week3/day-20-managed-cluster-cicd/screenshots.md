# Day 20 screenshots (2026-12-19 to 20)

- `screenshots/01-aks-install-and-health-proof.png` - on AKS: namespace and secret created, `helm install` of the pipeline SHA-tagged image (revision 1, deployed), rollout status successful, and the in-cluster curl returning the healthy JSON.

Pipeline evidence (green run 50503944710, red run 50591280737, Docker Hub tag checks) is recorded with run IDs and digests in notes.md and command-log.md.
