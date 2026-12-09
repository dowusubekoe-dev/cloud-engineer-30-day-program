# Day 13 command log

Azure identity for the pipeline (2026-12-08; GUIDs held in the
repo secrets and the Azure portal, not in these docs):

```bash
# App registration + service principal
az ad app create --display-name "gh-actions-smartlead-deploy"
az ad sp create --id <app-id>

# Federated credential (subject in GitHub's ID-based form, Issue 1)
az ad app federated-credential create --id <app-object-id> \
  --parameters @fedcred.json

# Least-privilege roles
az role assignment create --assignee-object-id <sp-object-id> \
  --assignee-principal-type ServicePrincipal --role "AcrPush" \
  --scope <acr-resource-id>
az role assignment create --assignee-object-id <sp-object-id> \
  --assignee-principal-type ServicePrincipal \
  --role "Container Apps Contributor" --scope <rg-resource-id>

# Verify the assignments exist (list lags a minute behind create)
az role assignment list --all \
  --query "[?principalId=='<sp-object-id>']"
```

GitHub: three repository secrets on crewsite-smartlead
(AZURE_CLIENT_ID, AZURE_TENANT_ID, AZURE_SUBSCRIPTION_ID), then the
workflow file committed and pushed, which is itself the trigger.
