# Day 8 command log - Azure foundations and Terraform state (2026-11-27)

Resource group and Terraform state storage, created with the Azure CLI
(Terraform itself is deliberately not the tool that creates its own state
store):

```bash
az group create -n rg-smartlead -l eastus2
az storage account create -n stderektfstate -g rg-smartlead -l eastus2 --sku Standard_LRS
az storage container create -n tfstate --account-name stderektfstate
```

Terraform against the azurerm backend (provider azurerm 3.117.1,
backend: rg-smartlead / stderektfstate / container tfstate /
key smartlead.tfstate):

```bash
terraform init
terraform plan
```

Result: init succeeded against the remote backend, the state blob
`smartlead.tfstate` was verified in the container, and `plan` reported
"No changes. Your infrastructure matches the configuration." (saved as
terraform/plan-day8.log in smartlead-on-azure). The empty plan is the
Day 8 proof: the pipeline works and nothing exists yet that Terraform
did not account for.
