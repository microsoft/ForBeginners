# Troubleshooting guide

Use these checks before retrying a deployment. Keep the `.azure/` environment files while investigating; they contain the settings azd needs to identify the intended environment.

## Provisioning and deployment

If provisioning fails, check that Azure CLI and azd are signed in to the intended account and subscription. Review the failing resource, selected region, model availability, quota, and role assignments before changing configuration.

Use `azd provision --preview` to review infrastructure changes before applying them. Do not delete the `.azure/` directory or remove Azure resources as a first troubleshooting step. The [deployment guide](deployment.md) explains the environment and cleanup commands; `azd down --force --purge` deletes resources without another confirmation and permanently purges supported soft-deleted resources.

For an application-only code change, `azd deploy` redeploys the app; it does not apply infrastructure changes. Use `azd show` to review the selected environment and deployed endpoints.

## Container App startup and logs

Check the Container App revision and startup logs in the Azure portal. Confirm the image deployed successfully and that the app's managed identity can access its Microsoft Foundry project and any configured search resources.

For browser issues, use the browser developer tools to inspect failed requests and console errors. Refreshing the page can help after a deployment, but it does not fix an application or configuration error.

## Agent, conversation, and search issues

- **Agent creation or response failure**: Confirm the project endpoint, agent name and version, model deployment, region, quota, and the runtime identity's **Foundry User** role. A classic `asst_...` assistant ID is not a current agent-version reference.
- **Conversation history does not appear**: The app uses Foundry conversations and Responses. Its legacy `thread_id` cookie stores a conversation ID for frontend compatibility; it is not a classic thread ID. The app reuses the conversation only when its ID and agent match.
- **File Search does not include updated files**: File Search ingests files from `src/files/` when the app creates a new agent version. Restarting or redeploying does not reingest them automatically.
- **Azure AI Search returns no results or fails**: Confirm the project has an Azure AI Search connection and that the configured index, embedding deployment, and vector dimensions match. The bundled CSV is uploaded only when the index is first created; see the [Search setup guide](ai_search.md) before changing indexed data.

## Getting help

Review the current [Microsoft Foundry documentation](https://learn.microsoft.com/azure/foundry/), the [Azure Container Apps troubleshooting guide](https://learn.microsoft.com/azure/container-apps/troubleshooting), and the [Azure Developer CLI reference](https://learn.microsoft.com/azure/developer/azure-developer-cli/reference). When sharing an error, remove credentials, customer data, and other sensitive values.
