# Get comfortable with azd

Azure Developer CLI (azd) uses an application template to connect your code to its Azure infrastructure. You do not need to memorise every command before exploring this repository.

Start with [Chapter 1: Foundation in AZD for Beginners](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-01-foundation/README.md). It covers installation, authentication and a first deployment with guided explanations.

## Check the right prerequisites

This sandbox declares azd >= 1.14.0 in `.azd-setup/azure.yaml`. The host also needs Azure CLI for its hooks; Azure CLI and azd have separate sign-in sessions.

The newer [Microsoft Foundry extension walkthrough](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-02-ai-development/microsoft-foundry-integration.md) requires azd >= 1.37.0 and explains the `microsoft.foundry` bundle. That is a different workflow: installing it does not automatically migrate this template's SDKs or Container Apps service.
