# Week 4: the senior layer

Observability and SLOs, a timed incident simulation, system
design, and support runbooks, all on the Week 3 lab: the 3-node
kubeadm cluster (control plane plus two workers, each now
2 vCPU / 2048 MB after the Day 22 resize) running the SmartLead
app under Argo CD.

| Day | Build | Status |
|---|---|---|
| 22 | Observability: structured JSON request logging and a Prometheus `/metrics` endpoint in the app, Prometheus and Grafana installed as trimmed Helm releases, scrape annotations with a NetworkPolicy for the scrape path, two dashboards kept as code, three alert rules, an ntfy notification receiver proven firing and resolved end to end | Complete (2026-12-22), evidence in [day-22-observability](day-22-observability) and the monitoring pack in [observability](observability) |

Working files: `observability/` holds the monitoring pack as
applied (Prometheus and Grafana values, the scrape
NetworkPolicy, both dashboard JSONs). Alertmanager's receiver
config and the Grafana admin password live in local values
files outside this repo by design; the day notes say what is
configured without printing either value.
