## Day 11 - Identity and secrets (2026-12-03)

Built by Muse at Derek's direction ("Build Day 11"), every step verified
live; Derek's part is the drill recording and the portal screenshots pass.

- Pre-change terraform plan empty? Yes. Baseline plan before any change:
  "No changes. Your infrastructure matches the configuration." App state
  confirmed first: ca-smartlead live, /health 200, identity UserAssigned
  only (id-smartlead, principal fee45394-cf3a-46c5-8ec4-665ebf76059d).
- Secrets inventory (taken before moving anything, per the session plan):
  the live container app had NO env vars and NO secrets configured. The
  app code reads exactly one environment value, DATABASE_URL
  (app/database.py), unset in Azure, so the app runs its SQLite default.
  The one real secret in the SmartLead system is the n8n webhook header
  secret (added 2026-11-29). Nothing else exists to move; the Day 12
  database and Redis secrets do not exist yet.
- Vault created: kv-derek-smartlead, Standard SKU, RBAC authorization ON,
  purge protection OFF (lab only; a production vault keeps it on).
  Terraform: terraform/keyvault.tf. Two adaptations to the guide block,
  recorded here: (1) the guide referenced the container app's
  identity[0].principal_id, but the app has no system-assigned identity;
  the Secrets User grant targets the user-assigned identity
  (azurerm_user_assigned_identity.smartlead), the same principal that
  holds AcrPull. (2) An operator grant was added (Key Vault Secrets
  Officer for the signed-in user): under RBAC authorization the vault
  creator gets no data-plane rights automatically, and the secret value
  was placed with the CLI after apply.
- Incident during the vault apply: the SSH connection dropped mid-apply
  (proxy pipe break). The vault existed in Azure but nothing was in
  state, and the state blob was left locked. Recovery, in order: checked
  Azure first (vault present, no role assignments yet), force-unlocked
  the state (lock 48427791), imported the vault into state, re-ran apply
  detached; it added only the two role assignments. No duplicates, no
  destroy. Later applies were run detached (nohup) for the same reason.
- Secrets moved to Key Vault: n8n-webhook-secret, set with
  `az keyvault secret set` (value read from the operator file in the
  command, never printed; first version 0f06db8239024362a217327818521054).
- App rewired: terraform/app.tf gained a secret block on
  azurerm_container_app.smartlead (name webhook-secret, versionless
  Key Vault secret ID, identity = id-smartlead) and a WEBHOOK_SECRET env
  var bound to it. Verified live after apply: az containerapp show lists
  the secret with its keyVaultUrl and the identity, env shows
  secretRef webhook-secret, no plain value anywhere, /health 200.
  Honest scope note: the app code does not yet read WEBHOOK_SECRET or
  validate the header (grep of app/*.py: no webhook/secret handling).
  The platform wiring is real and proven; teaching the app to validate
  the header is a code change for a later day.
- Secrets deleted from local config: the app never had a real .env
  (only .env.example, no values), so there was nothing to delete there.
  The webhook secret's VALUE exists in exactly one file on disk, the
  operator record _projects/_n8n/webhook-secret.txt (not in any git
  repo). It was NOT deleted: n8n's reconfiguration may need it, and the
  vault is now the system of record. Derek's call whether to delete it.
- Grep evidence (`git grep -i "password\|secret" -- ':!*.md'`):
  smartlead-on-azure: 9 matches, all identifiers and config (the app.tf
  secret block and comments, the vault URL, and day10 JSON's empty
  "passwordSecretRef": "" and "secrets": null). No values.
  _crewsite-smartlead: 1 match, a .gitignore comment. No values.
- Policy picked: built-in "Network interfaces should not have public
  IPs", definition 83a86a26-fd1f-447c-b59d-e51f44264114, fixed Deny
  effect, no parameters (verified with az policy definition show). This
  is the real policy behind the guide's "deny public IP" example; the
  guide's placeholder ID was replaced with this verified one.
  Assignment deny-public-ip-on-nic on rg-smartlead, enforcement on
  (terraform/policy.tf). az policy state list for the group returns
  evaluation rows for other definitions; this assignment's own first
  compliance rows were still pending at build time (new assignments
  evaluate within about 30 minutes). Recheck:
  az policy state list --resource-group rg-smartlead --filter
  "policyDefinitionName eq '83a86a26-fd1f-447c-b59d-e51f44264114'"
- Design-vs-built deltas against docs/architecture.md (target spec, not
  changed today): the vault has no Private Endpoint; the design's secret
  list (database string, Redis string, JWT key, email API key) does not
  exist yet and lands with Day 12; the design's policy line names a
  different policy ("Require Private Endpoint on PaaS", audit) than the
  one assigned today.
- Post-apply terraform plan: empty (plan-day11.log).
- Screenshots: the five portal/terminal captures in screenshots.md are
  the remaining item at commit time; CLI evidence for every claim above
  is in this note and plan-day11.log.

### Day 11 addendum (2026-12-03, later) — evidence pack completed by Muse

- Policy evaluation, settled: `az policy state list` filtered to the Day 11
  definition returns no rows because the assignment evaluates network
  interfaces and rg-smartlead contains **zero NICs** (verified:
  `az network nic list -g rg-smartlead` = 0). The assignment is live and
  enforcing; there is simply nothing in the group for it to evaluate yet.
  The first NIC created in the group is the first evaluated resource.
- CLI evidence filed beside the code (Day 10 pattern):
  terraform/day11-keyvault-show.json (vault + both role assignments),
  terraform/day11-containerapp-show.json (secret wired via keyVaultUrl),
  terraform/day11-policy-assignment.json.
- Screenshots: #4 of the prep list (terminal grep) is captured from the
  real output as screenshots/day11-03-terminal-grep.png. The four portal
  captures (vault overview, vault IAM, container app secrets, policy
  assignment) are still pending: the capture run stalled on the portal
  sign-in and Derek's Chrome then went offline; they will be taken in
  his Chrome when it is back, per his standing browser rule.
