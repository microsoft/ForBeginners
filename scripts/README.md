# Use the workshop template safely

This repository contains a customised Microsoft Foundry application in `.azd-setup/`. Start with that checked-in project rather than regenerating it: the root scripts are maintainer tools that can change files, sign-in state and Azure resources.

For guided learning, follow the [eight-module AZD for Beginners workshop](https://github.com/microsoft/AZD-for-beginners/blob/main/workshop/README.md). This guide explains the sandbox's operational boundaries; it is not evidence that your account, region or model quota has been validated.

## Prerequisites

Use the development container or an environment with Bash, Python, Azure CLI and Azure Developer CLI (azd). Use azd 1.40.2 or later for this guide; 1.40.2 was used for the provision-preview check. The template retains its historical declared minimum of 1.14.0, but that older version was not tested with these instructions. The separate Foundry extension workflow requires azd >= 1.37.0; it is not required for this template's existing Container Apps host.

Choose a dedicated disposable Azure resource group, confirm the subscription and region, and agree a cost budget before provisioning. You need permission to create the requested resources and assign roles: Contributor alone cannot create role assignments. Use appropriately scoped role-assignment permission, such as Role Based Access Control Administrator, where required.

Read [Chapter 1: Foundation](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-01-foundation/README.md) for installation and [Chapter 6: Pre-Deployment Validation](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-06-pre-deployment/README.md) for quota and SKU checks.

## Set up the environment

Azure CLI and azd maintain separate authentication sessions. Sign in with the intended workshop account, then create a new azd environment from the project directory.

Keep the generated `.azure/` directory local and ignored by Git. Do not copy its values into a public report or commit.

```bash
az login
azd auth login
```

These commands authenticate the two tools. Check the selected subscription before continuing.

```bash
cd .azd-setup
azd env new workshop-sandbox
```

The new environment isolates this exercise's configuration. Select only your approved subscription and a supported region; a region being listed does not guarantee available model quota.

The parameter file defaults to GPT-4o-mini `2024-07-18` with GlobalStandard capacity 80, search disabled, and text-embedding-3-small version `1` with Standard capacity 50 when search is enabled. The Bicep-only capacity defaults are 30; the azd parameter file overrides them. Review your actual environment values rather than relying on these defaults remaining available.

## Deploy after reviewing the plan

Azure resources incur charges while running, even if nobody is using the chat interface. Review the planned resources and costs before deploying, and do not reuse shared resource groups.

`azd up` alone does not make a template secure or production-ready. Confirm authentication, network access and monitoring settings before making a deployed endpoint available to others.

```bash
azd provision --preview
azd up
```

The preview shows proposed infrastructure changes without approving them for you. Stop if the scope, permissions, model availability or resource plan differs from your intended disposable environment.

## Verify the deployment

Use azd's application information to locate the deployed endpoint. Test a non-sensitive sample question and confirm that the configured data source and optional monitoring work before treating the exercise as successful.

If you change application code, verify redeployment separately. Do not assume that a successful infrastructure deployment proves the application is healthy.

```bash
azd show
azd deploy
```

`azd show` reports the application endpoints; `azd deploy` redeploys the application without being a substitute for provisioning infrastructure changes.

## Clean up

Run cleanup from the same `.azd-setup/` directory and selected environment that you used for deployment. Confirm its resource scope first: the following command removes resources without an additional confirmation prompt.

`--purge` permanently deletes supported soft-deleted resources. Afterward, inspect the approved resource group for leftovers and record whether deletion succeeded; do not delete local environment state while cleanup is unresolved.

```bash
azd down --force --purge
```

This is the workshop cleanup command. Do not run it against an environment containing resources you need to keep.

## Troubleshoot one failure at a time

Check the environment, subscription, region and model quota before retrying. Do not increase capacity or choose another subscription without understanding the cost and permission implications.

Follow [Chapter 7: Troubleshooting and Debugging](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-07-troubleshooting/README.md) for a structured investigation. Share redacted error messages, tool versions and the failing step, not access tokens or environment files.

## Review security before sharing

Keep `.azure/`, `.env*`, publishing profiles and credentials out of Git. Treat retrieved documents and user input as untrusted; do not allow them to grant agent tools extra permissions.

Content-recording traces can contain prompts, responses and personal data. Enable them only with permission and appropriate retention controls. Use managed identity and least-privilege role assignments where supported, and review the legacy regeneration script's key-based connection customisation before using it. Report vulnerabilities through [SECURITY.md](../SECURITY.md), not public issues.

## Maintain or regenerate a separate copy

The checked-in template records upstream version 1.0.4. The root `2-setup-azd` script initialises the upstream branch you select, defaulting to mutable `main`; this may produce a different SDK generation or architecture. It now refuses to overwrite an existing `azure.yaml`. Back up your work and use a separate disposable copy when regenerating.

The customiser selects Sweden Central, GPT-4.1 `2025-04-14`, chat capacity 100, text-embedding-3-large, search and content-recording tracing. It also changes the Foundry connection to use an API key. These are legacy workshop choices, not a production security recommendation or a guarantee of current model availability.

The Bash-only root scripts have distinct responsibilities:

| Script | Purpose and boundary |
|---|---|
| `1-setup-auth` | Signs in both CLIs; prints account information to the terminal, so do not publish its output |
| `2-setup-azd` | Regenerates and customises a separate template copy and installs its Python dependencies; refuses an existing template |
| `0-additional-models` | Modifies Bicep/parameters from the reviewed JSON model list; requires `jq`, creates backups and does not provision Azure resources |
| `3-teardown-azd` | Cleans a single locally recorded environment, optionally deletes the local template copy, then signs out both CLIs; preserves state and exits on failed or ambiguous cleanup |

Review model names, versions, SKUs and quota before using `0-additional-models.json`; it is a workshop example, not a catalogue of models available in your region. Do not add a deployment already supplied by the base template. Learn the underlying configuration in [Chapter 4: Infrastructure and Deployment](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-04-infrastructure/README.md) rather than copying an unverified model example.

## Continue learning

This sandbox is a starting point for experimentation. The course provides the structured path and additional explanations that are deliberately not duplicated here.

Use [Chapter 3: Configuration and Authentication](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-03-configuration/README.md) for environments and identity, [Chapter 8: Production and Enterprise Patterns](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-08-production/README.md) for production considerations, and the [workshop wrap-up](https://github.com/microsoft/AZD-for-beginners/blob/main/workshop/docs/instructions/7-Wrap-up.md) for next steps.
