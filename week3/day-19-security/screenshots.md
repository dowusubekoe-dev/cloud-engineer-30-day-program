# Day 19 screenshots (2026-12-19)

- `screenshots/01-audit-rbac-session.png` - the audit output (4 Calico pods, only the default service account, baseline cluster role bindings), the first apply failing on the wrong working directory, and the no/no/no can-i answers that exposed it. The corrected apply and the yes/no/no proof are in command-log.md.

All other Day 19 proofs (Pod Security rejection, NetworkPolicy before/after, secret byte count) were captured as terminal output and are recorded verbatim in command-log.md and notes.md.
