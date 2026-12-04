# Week 1 (Days 1-7): one AWS reference architecture, built day by day

Week 1 of the [Cloud Engineer 30-Day Program](../README.md). The step-by-step
steps for every day live in the [program guide](../guide/program-guide.md);
this page is the index to the week's evidence.

A three-tier VPC (10.20.0.0/16) across two availability zones, built to
production patterns on a $10/month budget guard: IAM least privilege, private
app and data tiers, an ALB fronting an Auto Scaling group, and RDS Multi-AZ
with failover and restore tests. Week 1 completed 2026-11-25; the billable
stack was torn down the same week and the state verified empty.

| Day | Build | Evidence |
|---|---|---|
| 1 | IAM deep refresh: hand-written policies, permission boundary and SCP templates, budget alert | [day-01-iam](day-01-iam) |
| 2 | VPC networking: 6 subnets, per-tier routing, NAT, chained security groups, S3 endpoint, flow logs | [day-02-network](day-02-network) |
| 3 | Compute and storage: launch template, ALB + ASG, IAM roles with no stored keys, private versioned S3 | [day-03-compute](day-03-compute) |
| 4 | RDS and data: Multi-AZ PostgreSQL, read replica, failover and snapshot-restore tests, restore runbook | [day-04-data](day-04-data) |
| 5 | Security and compliance: GuardDuty, Config, Security Hub, a deliberate misconfiguration caught and fixed | [day-05-security](day-05-security) |
| 6 | Terraform rebuild of the week's architecture, with a drift drill | [day-06-terraform](day-06-terraform) |
| 7 | HA, cost review, and the Week 1 architecture defence | [day-07-checkpoint](day-07-checkpoint) |

The week's architecture is drawn in [architecture-diagram.md](architecture-diagram.md).
