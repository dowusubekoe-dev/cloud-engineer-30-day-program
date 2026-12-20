# Day 20 screenshots (2026-12-19 to 20)

- `screenshots/01-aks-install-and-health-proof.png` - on AKS: namespace and secret created, `helm install` of the pipeline SHA-tagged image (revision 1, deployed), rollout status successful, and the in-cluster curl returning the healthy JSON.

- `screenshots/02-pipeline-runs-actions.png` - the Actions history: run #1 green on main (6ea2ce8, 1m 27s), run #2 red on the day20-red-gate-proof branch (9d76573, 57s, the deliberate certifi CRITICAL), run #3 in progress on the Day 20 close-out commit. Run IDs, conclusions, and the Docker Hub tag checks are recorded in notes.md and command-log.md.
