# Day 18 issues log

## Issue 1: Second terminal cannot reach the cluster (EKS endpoint error returns)

**Symptom.** In a newly opened WSL terminal, `kubectl -n lab get hpa -w` failed repeatedly with DNS lookup errors for an `*.eks.amazonaws.com` endpoint and "Unable to connect to the server".
**Detection.** The endpoint named in the error: not the lab's API server.
**Troubleshooting.** The first terminal worked throughout. The difference between the shells was the environment: `KUBECONFIG` had been exported only in the first terminal, so the new shell fell back to the default `~/.kube/config`, the stale EKS configuration from Day 16's Issue 2.
**Root cause.** Environment variables are per-shell. A kubeconfig selection made in one terminal does not exist in any other.
**Resolution.** `export KUBECONFIG=~/.kube/config-lab` in the new terminal restored lab access immediately. The durable option, one line appending the export to `~/.bashrc`, was identified and left to Derek's decision, since it makes the lab the default context in every future shell.
**Prevention.** Treat "works in one terminal, not another" as an environment difference until proven otherwise, and read the endpoint in any kubectl connection error before suspecting the cluster.
**Status.** Resolved.

## Issue 2: Kubeconfig file permissions flagged by Helm

**Symptom.** `helm lint` and `helm template` warned that `/home/dev-dowusubekoe/.kube/config-lab` is group-readable and world-readable.
**Detection.** The warning text in Helm's output during the chart verification step.
**Troubleshooting.** The file had been created by redirecting `vagrant ssh ... cat` output, which lands with default 644 permissions. A kubeconfig contains a client certificate and key with cluster-admin rights.
**Root cause.** A credential file created by shell redirection inherits the umask, not the restrictive permissions kubectl or ssh would set.
**Resolution.** `chmod 600 ~/.kube/config-lab`; the warnings stopped and cluster access was unaffected.
**Prevention.** Any file that carries credentials gets its permissions checked at creation, whatever tool produced it. Lint and template output is worth reading in full; this warning would have been easy to scroll past.
**Status.** Resolved.
