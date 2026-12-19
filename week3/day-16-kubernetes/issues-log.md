# Day 16 issues log

## Issue 1: Third VM will not start, VERR_UNRESOLVED_ERROR

**Symptom.** `vagrant up` booted k8s-control-plane and k8s-worker-1, then failed on k8s-worker-2: `VBoxManage.exe: error: Unresolved (unknown) host platform error. (VERR_UNRESOLVED_ERROR)`, E_FAIL (0x80004005).
**Detection.** The vagrant output, then the VM's own log instead of a guess: `E:\virtual_machines\devops-lab\k8s-worker-2\Logs\VBox.log` shows `pgmR3PhysInitAndLinkRamRange failed` with `Unhandled error 1455`.
**Troubleshooting.** Error 1455 is the Windows code for ERROR_COMMITMENT_LIMIT, "the paging file is too small for this operation to complete". Checking the host confirmed it: 32 GB RAM, commit limit 33.9 GB with 33.6 GB already committed, and the pagefile was a fixed E: pagefile capped at 512 MB initial / 2,048 MB max, already grown to its cap.
**Root cause.** The commit ceiling on the host was RAM plus a 2 GB pagefile. Windows, WSL (capped at 16 GB), and the first two VMs consumed nearly all of it, so VirtualBox could not commit worker-2's 1 GB of RAM and reported the failure as an opaque platform error.
**Resolution.** Set the E: pagefile to a fixed 16,384 MB initial and maximum from an elevated PowerShell (`Win32_PageFileSetting` via CIM), rebooted Windows, and booted all three VMs fresh. After the reboot: pagefile allocated 16,384 MB, commit limit 47.9 GB, committed 21 GB, all three nodes running.
**Prevention.** Size the pagefile for the real peak commit of the whole workload (WSL cap plus every VM plus the host), not the Windows default leftovers. When VirtualBox reports an unresolved platform error, read the VM's VBox.log before touching anything; the numeric Windows error underneath is the diagnosis.
**Status.** Resolved.
STAR: yes

## Issue 2: kubectl talks to a cluster that no longer exists

**Symptom.** `kubectl get nodes` from WSL failed with a DNS lookup error for an `*.eks.amazonaws.com` endpoint.
**Detection.** Reading the endpoint in the error: the kubeconfig in use was not the lab's.
**Troubleshooting.** `~/.kube/config` turned out to be a leftover EKS configuration. The lab cluster was healthy the whole time; the client was aimed at the wrong place.
**Root cause.** One default kubeconfig file had accumulated a context from an earlier EKS exercise, and nothing pointed kubectl at the home lab.
**Resolution.** Pulled the lab kubeconfig from the control plane into its own file, `~/.kube/config-lab`, and exported KUBECONFIG for lab sessions. The EKS config is left intact for anything that still needs it. `kubectl get nodes` then showed all three lab nodes Ready.
**Prevention.** One kubeconfig file per cluster, named for the cluster, selected explicitly per session. A shared default config silently retargets every command.
**Status.** Resolved.
