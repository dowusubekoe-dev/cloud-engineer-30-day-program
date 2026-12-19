# Day 18 screenshots - Helm, ingress, and HPA evidence

Terminal screenshots captured during the session, filed in `screenshots/`:

- `screenshots/01-chart-folder.png` - The stripped chart skeleton: Chart.yaml and values.yaml written by hand, templates/ emptied of the scaffold's samples.
- `screenshots/02-helm-history.png` - The values-change proof: upgrade to replicaCount=3 (revision 2, third pod Running), upgrade back to 2 (revision 3), and `helm history` showing the full lineage with revision 3 deployed.
- `screenshots/03-ingress-controller-svc.png` - The ingress-nginx controller service as NodePort: 80:31746/TCP, 443:32052/TCP, the port the external proof used.
- `screenshots/04-hpa-scaling.png` - The second load phase on the HPA watch: utilization climbing through 73%/60% and replicas moving 4 to 5, then settling just under target.

Recorded as terminal text in the command log rather than screenshots: the helm template render matching the Day 16 manifests, the install and rollout, the external curl through the ingress returning the healthy JSON, the first load phase (2 to 4 replicas at 110%), and the final equilibrium at 5 replicas and 59%/60%.
