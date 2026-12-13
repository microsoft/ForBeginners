# Explore the template before deploying

Now that you know what azd does, locate `.azd-setup/azure.yaml`. It identifies the Python application service, the Container Apps host and the scripts run before or after deployment.

Then inspect `.azd-setup/infra/main.bicep` and `main.parameters.json`. Bicep describes Azure resources; the parameter file supplies values, including defaults that environment variables can override.

## Connect configuration to resources

The checked-in parameter file defaults to GPT-5.4-mini version `2026-03-17`, with Azure AI Search disabled. Setup scripts can apply additional model-capacity settings, so check the values in your azd environment before provisioning. A model's name alone does not guarantee availability or quota in your region.

Follow [Chapter 3: Configuration and Authentication](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-03-configuration/README.md), [Chapter 4: Infrastructure and Deployment](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-04-infrastructure/README.md) and [Chapter 6: Pre-Deployment Validation](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-06-pre-deployment/README.md) to understand environment values, role assignments, deployment SKUs and quota checks before provisioning.
