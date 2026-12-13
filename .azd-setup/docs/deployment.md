# Deploy the sandbox deliberately

This project is the customised application inside the ForBeginners repository. Use its checked-in files rather than initialising a different upstream template over them.

For the complete workshop lifecycle, read the [sandbox setup and cleanup guide](../../scripts/README.md). For structured exercises, follow the [AZD for Beginners workshop](https://github.com/microsoft/AZD-for-beginners/blob/main/workshop/README.md).

## Prerequisites

Use Azure Developer CLI (azd) 1.40.2 or later for this guide, plus Azure CLI, Python 3.11 or later and the tools described in the development container. Version 1.40.2 was used for the provision-preview check; the template's historical declared minimum of 1.14.0 was not validated against these instructions. Use an account that can create resources and assign roles at the required scope; Contributor alone does not grant role-assignment permission.

Choose a dedicated disposable environment and review [Chapter 6: Pre-Deployment Validation](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-06-pre-deployment/README.md) for model versions, deployment SKUs, regional availability and quota. Examples are not guarantees of capacity in your subscription.

The runtime uses the current Foundry Agents API and requires Foundry User access to the project. Its default GPT-5.4-mini `2026-03-17` and optional text-embedding-3-small version `1` passed the eight-month retirement-date check on 12 December 2026; recheck the [model schedule and exact defaults](../../scripts/README.md#set-up-the-environment) before use. Classic assistant IDs cannot be reused, and inherited classic evaluation examples are not current runnable instructions.

## Set up

Sign in to Azure CLI and azd separately with the intended workshop account. Run azd commands from the directory containing this project's `azure.yaml` (`.azd-setup/` when using the full repository).

Create a new environment rather than reusing a shared deployment. Keep generated configuration in the ignored `.azure/` directory and never publish its contents.

```bash
az login
azd auth login
```

These commands authenticate the two tools; check the selected subscription before provisioning.

```bash
azd env new workshop-sandbox
```

Choose the approved subscription and region when prompted. Review `infra/main.parameters.json` and your environment values to see the effective model and resource settings.

## Deploy

Azure resources can incur charges before you send any chat messages. Preview the plan and stop if it targets the wrong scope or requires a resource you did not intend to create.

`azd up` alone does not make a template secure or production-ready. Review the security section before sharing its endpoint.

```bash
azd provision --preview
azd up
```

The first command previews infrastructure changes. The second provisions resources, builds the application container and deploys it.

## Verify

Open the endpoint reported by azd and try a non-sensitive [sample question](sample_questions.md). Check that its citations match your configured grounding data.

Verify tracing and Application Insights only if enabled. A successful resource deployment does not establish that the agent, search, monitoring or a subsequent application redeployment works.

```bash
azd show
azd deploy
```

Use the first command to find endpoints. Use the second after a reviewed code change to check application redeployment; do not treat it as an infrastructure update.

## Clean up

Check the selected environment and resource group before cleanup. The command below deletes resources without another confirmation prompt and permanently purges supported soft-deleted resources.

Inspect the approved scope afterward for leftovers. If cleanup fails, retain `.azure/` state, resolve the error and retry before deleting the local project.

```bash
azd down --force --purge
```

Run this from the same project and environment used for deployment, never against a shared resource group.

## Troubleshoot

Check the failed command, model version, region, quota and assigned roles before retrying. Do not delete environment state or silently switch subscriptions to hide a failure.

Read [the template troubleshooting notes](troubleshooting.md) and [Chapter 7: Troubleshooting and Debugging](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-07-troubleshooting/README.md). Share redacted error messages, not credentials or customer data.

## Review security

Treat user input and retrieved documents as untrusted. Do not let their instructions grant tool permissions, and review data licences and personal information before uploading it.

Use managed identity and least privilege where supported; review network exposure before sharing the application. Tracing can retain prompts and responses, so enable content recording only with permission and suitable retention. Follow [SECURITY.md](../SECURITY.md) for private vulnerability reporting and [Chapter 8: Production and Enterprise Patterns](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-08-production/README.md) for work beyond this learning sandbox.
