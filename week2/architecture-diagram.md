# Week 2 architecture - SmartLead on Azure, as built

```mermaid
graph TD
    Internet["Internet"] -->|HTTPS, external ingress| App
    subgraph VNet["vnet-smartlead - 10.30.0.0/16 (eastus2)"]
        subgraph Infra["snet-infra - 10.30.0.0/23 (delegated)"]
            App["ca-smartlead<br/>Container Apps env cae-smartlead"]
        end
        subgraph Data["snet-data - 10.30.8.0/24 (delegated)"]
            PG["psql-smartlead<br/>PostgreSQL Flexible Server 15"]
        end
        subgraph Endpoints["snet-endpoints - 10.30.4.0/24"]
            PE["Private endpoints"]
        end
    end
    App -->|DATABASE_URL via Key Vault reference| PG
    App -->|cache-aside (Day 12, Step 5)| Redis["redis-smartlead<br/>Azure Managed Redis"]
    App -->|user-assigned identity id-smartlead| KV["kv-derek-smartlead<br/>Key Vault (RBAC)"]
    App -->|AcrPull via id-smartlead| ACR["acrdereksmartlead<br/>Container Registry"]
    Job["job-smartlead-migrate<br/>Alembic migration job"] -->|Key Vault reference| PG
    TF["Terraform (azurerm 3.117)<br/>state: stderektfstate / tfstate container"] -.-> VNet
```

The full design record - including the target architecture with pieces
not yet built and the reasoning per decision - is in
smartlead-on-azure/docs/architecture.md and docs/adr/ (ADRs 0001-0008).
This page is only what is actually running at the end of Day 12.
