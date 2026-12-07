# Day 9 diagram - SmartLead network as built

The design I approved on 2026-11-29 and applied on 2026-11-30. The
deciding constraint: a Consumption-only Container Apps environment needs
a dedicated subnet of /23 or larger, and private endpoints cannot share
that delegated subnet, so the endpoints got their own /24.

```mermaid
graph TD
    Internet["Internet"] -->|HTTPS, external ingress| CAE

    subgraph VNet["VNet vnet-smartlead - 10.30.0.0/16 (eastus2)"]
        subgraph Infra["snet-infra - 10.30.0.0/23<br/>delegated: Microsoft.App/environments<br/>NSG: nsg-infra (no custom rules)"]
            CAE["Container Apps environment<br/>cae-smartlead"]
            CAE --> App["ca-smartlead (SmartLead API)"]
        end
        subgraph Endpoints["snet-endpoints - 10.30.4.0/24<br/>NSG: nsg-endpoints<br/>deny-internet-inbound, priority 100"]
            PE["Private endpoints<br/>(data services, as each day adds them)"]
        end
        subgraph Data["snet-data - 10.30.8.0/24<br/>delegated: Microsoft.DBforPostgreSQL/flexibleServers<br/>(added Day 12)"]
            PG["psql-smartlead<br/>10.30.8.4"]
        end
    end

    App -->|private DNS| PG
    DNS["Private DNS zones<br/>postgres zones, VNet-linked"] -.-> PG
```

Notes:

- Every subnet carries an NSG association from day one, even the empty
  nsg-infra: an empty NSG still enforces Azure's default rules
  (AllowVnetInBound/OutBound, DenyAll), so VNet-internal traffic works
  and nothing extra is exposed.
- A temporary subnet, snet-diag (10.30.12.0/24, delegated to Container
  Instances), was added on 2026-12-07 purely to diagnose the Day 12
  migration failure and is removed at Day 12 close-out.
- The full target design (including pieces not yet built, such as
  Front Door) lives in smartlead-on-azure/docs/architecture.md with
  ADRs 0001-0008. This file is the as-built network only.
