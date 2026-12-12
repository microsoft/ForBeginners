# Explore the template before deploying

Now that you know what azd does, locate `.azd-setup/azure.yaml`. It identifies the Python application service, the Container Apps host and the scripts run before or after deployment.

Then inspect `.azd-setup/infra/main.bicep` and `main.parameters.json`. Bicep describes Azure resources; the parameter file supplies values, including defaults that environment variables can override.

## Connect configuration to resources

The checked-in defaults and the root regeneration script are not identical. For example, the parameter file defaults to GPT-4o-mini with search disabled, while the customiser selects GPT-4.1, enables search and requests different capacity. A model's name alone does not guarantee availability or quota in your region.

Follow [Chapter 3: Configuration and Authentication](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-03-configuration/README.md), [Chapter 4: Infrastructure and Deployment](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-04-infrastructure/README.md) and [Chapter 6: Pre-Deployment Validation](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-06-pre-deployment/README.md) to understand environment values, role assignments, deployment SKUs and quota checks before provisioning.
