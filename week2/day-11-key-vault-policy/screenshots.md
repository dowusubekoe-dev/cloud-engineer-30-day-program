## Day 11 (2026-12-03) — identity and secrets

1. day11-04-keyvault-overview.png — Key Vault overview (portal),
   captured 2026-12-06 in Derek's Chrome: kv-derek-smartlead in
   rg-smartlead, East US 2, Standard, Vault URI
   https://kv-derek-smartlead.vault.azure.net/, soft-delete Enabled,
   purge protection Disabled. CLI equivalent also filed as
   terraform/day11-keyvault-show.json.
2. day11-05-keyvault-iam.png — Key Vault Access control (IAM), role
   assignments (portal), captured 2026-12-06: Key Vault Secrets User
   for id-smartlead (managed identity, this resource), Key Vault
   Secrets Officer for the operator (this resource), Owner inherited
   from the subscription.
3. day11-06-container-app-secrets.png — Container app Secrets page
   (portal, under Security in this portal version), captured
   2026-12-06: webhook-secret and database-url listed, values masked.
   Corroborated by day11-07-container-app-env-vars.png: WEBHOOK_SECRET
   and DATABASE_URL both "Reference a secret" on revision
   ca-smartlead--0000002. CLI equivalent filed as
   terraform/day11-containerapp-show.json.
4. day11-03-terminal-grep.png — the repo grep for password/secret in both
   repos, rendered from the real output: identifiers and config only, no
   secret values.
5. day11-08-policy-assignment.png — Azure Policy assignment detail
   (portal), captured 2026-12-06: deny-public-ip-on-nic on rg-smartlead,
   assigned by dowusubekoe@outlook.com, enforcement Default.
   Corroborated by day11-09-policy-definition.png: the built-in policy
   "Network interfaces should not have public IPs" (83a86a26, v1.0.0)
   with available effect Deny; the compliance page showed the
   assignment Compliant (0 of 0 non-compliant). CLI equivalent filed
   as terraform/day11-policy-assignment.json. Compliance rows: none,
   because the group holds zero network interfaces for the policy to
   evaluate (verified by CLI).
