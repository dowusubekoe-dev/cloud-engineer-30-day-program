# Day 2 issues log

Format per issue: symptom, how it was troubleshooted, root cause,
resolution (with the commands or scripts used), and status.

## No operational incidents recorded for Day 2

The VPC build (VPC, six subnets, IGW, NAT, route tables, flow logs,
chained security groups) went in as designed; the day's record shows
no failure to troubleshoot. Two entries are kept here because they are
the day's real engineering content:

## Entry 1: Accepted design risk - one NAT gateway for two AZs

**What.** Both AZs' private route tables point at a single NAT gateway
in us-east-1a (about $32/month instead of double).

**Risk accepted.** If us-east-1a fails, us-east-1b's private subnets
lose internet egress too, even though they are healthy. The production
pattern is one NAT per AZ. For a training build the saving wins; the
failure mode is named in notes.md so it can be stated in an interview
instead of discovered in one.

**Status.** Accepted, documented.

## Entry 2: Worked troubleshooting method (drill, not an incident)

"A private instance cannot reach S3" - the five checks, in order:
route table association and path (endpoint prefix-list route or NAT),
the gateway endpoint's attachment and policy, DNS resolution from the
instance, security group egress on 443, and NACLs in both directions
(stateless: ephemeral return ports 1024-65535 must be allowed inbound).
The full walkthrough is in notes.md.
