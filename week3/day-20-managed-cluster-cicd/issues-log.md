# Day 20 issues log (2026-12-19 to 20)

## 1. Guide's VM size not allowed for the subscription

- Symptom: `az aks create --node-vm-size Standard_B2s` failed with BadRequest: the size is not allowed in this subscription in eastus2.
- Detection: the error message itself, which also listed every allowed SKU.
- Troubleshooting: read the allowed list instead of guessing; the current-generation successor Standard_B2s_v2 was on it.
- Root cause: the v1 B-series is retired for this subscription/region; the guide's size predates that.
- Resolution: moved to the v2 successor (which then hit issue 2).
- Prevention: SKU availability is subscription-and-region specific; check `az vm list-skus` for the actual subscription before writing a size into a plan.
- Status: resolved.
- STAR: no

## 2. Allowed size, zero quota

- Symptom: Standard_B2s_v2 create failed with ErrCode_InsufficientVCPUQuota: requested 2, remaining 0 for standardBsv2Family in eastus2.
- Detection: the quota error named the family and the remaining count.
- Troubleshooting: `az vm list-usage -l eastus2` showed which families actually had headroom; standardDSv3Family had 10 vCPUs free, standardBsv2Family was not the only zero (most v5 families were 0 too).
- Root cause: this subscription carries no Bs v2 quota in eastus2. SKU allowed and quota granted are separate gates.
- Resolution: created the cluster on Standard_D2s_v3, same 2 vCPU / 8 GB shape, from a family with verified quota.
- Prevention: verify size, family, and quota as three separate checks before provisioning, not after two failed creates.
- Status: resolved.
- STAR: yes (three-gate verification before provisioning)

## 3. Connection drop hid a successful create

- Symptom: repeated DNS failures (`Failed to resolve management.azure.com`) in WSL during the create sequence; the natural next step looked like "rerun the create."
- Detection: before rerunning, `az aks show -n aks-lab -g rg-smartlead` returned provisioningState Succeeded. The create had landed before the drop; the DNS error came from a later call.
- Troubleshooting: checked the resource state rather than trusting the last error message; also confirmed the same flapping was dropping unrelated connections, pointing at the local link, not Azure.
- Root cause: an unstable local internet connection (Ghana, VPN path) interrupting CLI calls at random points in the sequence.
- Resolution: did not rerun the create; fetched credentials when a connection window opened and continued the sequence.
- Prevention: when a command's outcome is unknown, check the actual state before repeating it. A blind rerun here would have wasted time on an "already exists" error at best.
- Status: resolved.
- STAR: yes
