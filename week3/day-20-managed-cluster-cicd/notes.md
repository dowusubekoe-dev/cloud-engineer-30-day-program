# Day 20 notes - Managed cluster + CI/CD pipeline (2026-12-19 to 20)

Goal: the same app on a managed cluster, shipped by a pipeline, then torn down. Two halves: a CI pipeline that builds, scans, and publishes the image, and a time-boxed AKS cluster that runs exactly the artifact the pipeline produced.

## The pipeline: gate first, artifact second

`.github/workflows/week3-pipeline.yml` (filed copy in `week3/pipeline/`) runs on every push:

1. **Build** the Day 15 image from `week3/docker/`.
2. **Scan** it with Trivy, gated on CRITICAL: `--severity CRITICAL --exit-code 1`. The bar is the one Day 15 actually cleared (CRITICAL 0, with 214 total findings, most of them unfixable Debian OS packages). A gate on any finding would be permanently red and prove nothing; a gate at CRITICAL means green is a statement.
3. **Push**, only if the scan job succeeded, tagged with the full commit SHA: `dbekoe1/lab-app:<sha>`. The tag names the exact code and the exact scan result, so what ships is provable by name.

There is deliberately no cluster-deploy step. GitHub-hosted runners cannot reach the home lab cluster on its private network, and a step that can only time out would be theatre. The deploy proof is the AKS install below, using the pipeline's SHA tag.

**Green run:** run 50503944710 on commit 6ea2ce8, both jobs succeeded. Verified against Docker Hub's own API, not the runner's word: tag `6ea2ce8dd861eda738154a244e026b9dab545cf4` present, digest `sha256:05f05fd7...`, pushed 2026-12-19T15:19Z.

**Red run (the gate proof):** a throwaway branch changed one line, certifi back to the vulnerable 2026.7.22 pin that Day 15 fixed, and nothing else. Run 50591280737 completed with conclusion **failure**, and Docker Hub has no tag for that commit (checked: HTTP 404). The vulnerable build produced no deployable artifact, which is the entire point of a gate. The branch was deleted afterwards; main never carried the bad pin.

## AKS: three rejections before a cluster

The guide's one-line create assumes the SKU, the subscription, and the quota all agree. On this subscription they did not:

1. `Standard_B2s` (the guide's size): rejected. The v1 B-series is not allowed for this subscription in eastus2; Azure's error listed the allowed SKUs, and the v2 successor was among them.
2. `Standard_B2s_v2`: rejected. The standardBsv2Family vCPU quota in eastus2 is 0 on this subscription.
3. Quota checked before the third attempt (`az vm list-usage`): standardDSv3Family had 10 vCPUs free. `Standard_D2s_v3` (2 vCPU, 8 GB, the same shape as the B2s) created the cluster.

Mid-sequence, the local internet connection dropped repeatedly (DNS failures in WSL; the cluster create had in fact landed before one drop, which was only visible by checking `az aks show` afterwards: provisioningState Succeeded). The lesson is recorded in issues-log.md: when a command's outcome is unknown, check the state before repeating it.

The cluster: `aks-lab` in rg-smartlead, eastus2, Kubernetes 1.36 (node v1.36.6), one Standard_D2s_v3 node, node resource group `MC_rg-smartlead_aks-lab_eastus2`. Credentials were fetched to a separate kubeconfig (`~/.kube/config-aks`) so the AKS context could never be confused with the lab cluster's or the stale EKS config.

## The deploy proof

Namespace `lab` created, `lab-app-secret` created in-cluster (the chart references it by name only, by Day 18 design, so a fresh cluster needs it before install or the pods fail), then:

`helm install lab-app week3/k8s/lab-app -n lab --set image.tag=6ea2ce8dd861eda738154a244e026b9dab545cf4`

Rollout succeeded, both pods Running, and the running deployment's image was read back from the cluster: `dbekoe1/lab-app:6ea2ce8dd861eda738154a244e026b9dab545cf4`. An in-cluster curl to the Service returned the healthy JSON. The gated artifact is the deployed artifact, end to end.

## Teardown, verified

The cluster lived about 14 hours (the install proof finished the next morning after the overnight connection problems; roughly a dollar of node time). Teardown was `az aks delete --yes` without `--no-wait`, then verified rather than assumed: `az aks list -g rg-smartlead` returned 0 clusters and no `MC_` resource group remained anywhere in the subscription.

## What managed actually felt like

Against Day 16's kubeadm build: no control plane to assemble, no metrics-server to patch in, credentials in one command, and a current Kubernetes (1.36) instead of the lab's 1.35.9. The trade is the meter and the quota/SKU surface above: the platform is easier, the account is not.
