# Day 13 notes: pipeline and scale rules

## The pipeline (built 2026-12-08)

The deploy pipeline lives in the app repo (crewsite-smartlead) at
.github/workflows/deploy.yml, following this README's sketch:

- Trigger: push to main.
- Permissions: id-token: write, contents: read. Nothing more.
- azure/login@v2 with a federated (OIDC) credential. There is no
  password, client secret, or publish profile anywhere in the
  design; GitHub mints a short-lived token per run and Azure trusts
  it because of the federated credential on the app registration.
- Azure identity: app registration "gh-actions-smartlead-deploy",
  dedicated to this pipeline. It is deliberately NOT the app's
  runtime identity (id-smartlead): the thing that runs the app is
  not the thing that deploys it.
- Roles, least privilege: AcrPush on acrdereksmartlead only;
  Container Apps Contributor on rg-smartlead only.
- Federated credential: issuer token.actions.githubusercontent.com,
  audience api://AzureADTokenExchange, subject pinned to this repo's
  main branch in GitHub's ID-based form (see issues log #1).
- GitHub holds three repository secrets: AZURE_CLIENT_ID,
  AZURE_TENANT_ID, AZURE_SUBSCRIPTION_ID. All three are identifiers,
  not credentials; the trust itself is the federated credential.
- Build: az acr build with the image tagged by the commit SHA, so
  every deploy changes the template and produces a new revision
  (the fix for the Day 12 addendum's Issue 16, the silent no-op
  update under a mutable :latest tag).
- Deploy: azure/container-apps-deploy-action@v1 onto ca-smartlead.

First run (commit fc73ffc): failed at login, Issue 1. Fixed and
re-run the same evening. Attempt 2 and 3 then failed in the build
step on the registry permissions anatomy recorded as Issue 2.
Attempt 4 succeeded end to end: login, build (image tagged with
the commit SHA), deploy. Revision ca-smartlead--0000004, Healthy,
100% traffic, app answering 200.

One standing consequence: the app now runs a SHA-tagged image
while app.tf still names :latest, so the watcher's daily drift
plan will report the image line. That is expected pipeline drift,
not an accident: the pipeline owns the image from here, Terraform
owns the infrastructure. Formalizing it (an ignore_changes on the
image, or a variable the pipeline sets) belongs with the scale
work, not as a midnight edit.
