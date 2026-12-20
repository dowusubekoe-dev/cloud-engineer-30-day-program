# Day 20 command log (2026-12-19 to 20)

Pipeline:
- Workflow written to `.github/workflows/week3-pipeline.yml`, copy filed at `week3/pipeline/week3-pipeline.yml`; repo secrets DOCKERHUB_USERNAME / DOCKERHUB_TOKEN added in GitHub settings (values never in chat or files)
- Commit 6ea2ce8 pushed -> run 50503944710: build-and-scan succeeded (Trivy CRITICAL gate passed), push succeeded
- Hub API verification: tag 6ea2ce8dd861eda738154a244e026b9dab545cf4 present, digest sha256:05f05fd7..., pushed 2026-12-19T15:19:31Z

Red run:
- Branch day20-red-gate-proof, commit 9d76573: week3/docker/requirements.txt line 5 certifi 2026.10.18 -> 2026.7.22 (the Day 15 CVE pin)
- Run 50591280737: completed, conclusion failure
- Hub API check for tag 9d765733e7b88954915377aa11fcdc8618ac04b8: HTTP 404 (no artifact pushed)
- Branch deleted locally and remotely; main untouched

AKS create attempts:
- `az aks create -n aks-lab -g rg-smartlead --node-count 1 --node-vm-size Standard_B2s --generate-ssh-keys` -> BadRequest: VM size not allowed for this subscription in eastus2 (allowed list supplied in the error)
- Same with Standard_B2s_v2 -> ErrCode_InsufficientVCPUQuota: standardBsv2Family remaining 0 in eastus2
- `az vm list-usage -l eastus2` -> standardDSv3Family 0 used / 10 limit
- Same create with Standard_D2s_v3 -> cluster provisioned (confirmed via `az aks show`: provisioningState Succeeded) despite a local DNS/internet drop during the sequence

Deploy:
- `az aks get-credentials -n aks-lab -g rg-smartlead --file ~/.kube/config-aks` -> context merged into the separate file
- `kubectl create namespace lab`; `kubectl -n lab create secret generic lab-app-secret --from-literal=DATABASE_URL='<placeholder>'`
- `helm install lab-app week3/k8s/lab-app -n lab --set image.tag=6ea2ce8dd861eda738154a244e026b9dab545cf4` -> revision 1, deployed
- `kubectl -n lab rollout status deployment/lab-app` -> successfully rolled out; pods 1/1 Running x2
- Running image read back: dbekoe1/lab-app:6ea2ce8dd861eda738154a244e026b9dab545cf4
- `kubectl run aks-proof --image=curlimages/curl --restart=Never --rm -it -- curl -s http://lab-app.lab.svc.cluster.local/health` -> {"status":"healthy","service":"crewsite-smartlead","version":"0.1.0"}
- Cluster facts: Kubernetes 1.36 (node v1.36.6), eastus2, node aks-nodepool1-37818736-vmss000000, node RG MC_rg-smartlead_aks-lab_eastus2

Teardown:
- `az aks delete -n aks-lab -g rg-smartlead --yes` (no --no-wait)
- `az aks list -g rg-smartlead` -> 0 clusters; `az group list` -> no MC_ groups remain
