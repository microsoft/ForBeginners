
# Getting Started with Agents Using Azure AI Foundry: Deployment customization

This document describes how to customize the deployment of the Agents Chat with Azure AI Foundry. Once you follow the steps here, you can run `azd up` as described in the section below.

* [Use existing resources](#use-existing-resources)
* [Enabling and disabling resources provision](#enabling-and-disabling-resources-provision)
* [Customizing resource names](#customizing-resource-names)
* [Customizing model deployments](#customizing-model-deployments)

## Use existing resources
Be default, this template provisions a new resource group along with other resources.   If you already have provisioned Azure AI Foundry and Azure AI Foundry Project (not a hub based project), you might reuse these resources by setting:

To find the value:

1. Open the azure portal
2. Navigate to the AI foundry resource
3. Select projects in the sidebar and open the desired project
4. Oo to 'Resource Management' -> 'Properties' in the sidebar
5. Copy the value from 'Resource ID'

```shell
azd env set AZURE_EXISTING_AIPROJECT_RESOURCE_ID "/subscriptions/<your-azure-subid>/resourceGroups/<your-rg>/providers/Microsoft.CognitiveServices/accounts/<your-ai-services-account-name>/projects/<your-project-name>"
```

Notices that Application Insight and AI Search will not be created in this scenario.


## Enabling and disabling resources provision

By default, provisioning Application Insights is enabled, and AI Search is disabled.  The default setting can be changed by:

* To enable AI Search, run `azd env set USE_AZURE_AI_SEARCH_SERVICE true`
* To disable Application Insights, run `azd env set USE_APPLICATION_INSIGHTS false`

Once you disable these resources, they will not be deployed when you run `azd up`.

## Customizing resource names

By default, this template will use a naming convention with unique strings to prevent naming collisions within Azure.
To override default naming conventions, the following keys can be set:

* `AZURE_AIPROJECT_NAME` - The name of the Azure AI Foundry project
* `AZURE_AISERVICES_NAME` - The name of the Azure AI Foundry
* `AZURE_STORAGE_ACCOUNT_NAME` - The name of the Storage Account
* `AZURE_APPLICATION_INSIGHTS_NAME` - The name of the Application Insights instance
* `AZURE_LOG_ANALYTICS_WORKSPACE_NAME` - The name of the Log Analytics workspace used by Application Insights

To override any of those resource names, run `azd env set <key> <value>` before running `azd up`.

## Customizing model deployments

This app uses the current Foundry Agents API with `azure-ai-projects==2.3.0`, versioned prompt agents, conversations, and responses. It does not use classic threads and runs. Existing infrastructure already creates `Microsoft.CognitiveServices/accounts` and `accounts/projects`; hub-based projects are not compatible.

The default is `gpt-5.4-mini`, version `2026-03-17`, deployed as `GlobalStandard`. Verified on **2026-12-12**, its published retirement is **2027-09-21**, beyond the eight-month horizon of **2027-08-12**. Both File Search and Azure AI Search are supported for this individual model. The five regions allowed by `infra/main.bicep` support the model and both grounding tools. Regional availability does not guarantee subscription access, quota, or capacity.

Sources: [retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule), [model region availability](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure-region-availability?pivots=standard), and [agent model/tool support](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#tool-support-by-region-and-model). Recheck these before deployment.

File Search remains the default; this migration does **not** enable a paid Azure AI Search service by default. Optional Search continues to use the existing Basic SKU, one replica and one partition. The bundled search embeddings remain `text-embedding-3-small`, version `1`, with **100 dimensions**; do not substitute the additional `text-embedding-3-large` deployment without regenerating the data and index. Both embedding model versions retire on **2028-02-09**.

Embedding deployments now use `GlobalStandard`, which is available in all five allowed regions. The old Regional Standard SKU is not available for this embedding model in Sweden Central or West US 3. Global inference can process requests outside the deployment region; review the linked region-availability guidance, data-processing requirements, and pricing before provisioning. Existing environments using Search must explicitly update `AZURE_AI_EMBED_DEPLOYMENT_SKU` as shown below.

For an existing environment, old azd values are retained by the default-setting hooks. Explicitly update all three chat model settings shown below, plus `AZURE_AI_AGENT_DEPLOYMENT_NAME`. Clear classic `asst_...` values from `AZURE_EXISTING_AGENT_ID` and deprecated `AZURE_AI_AGENT_ID`; classic agents and conversation history are not automatically migrated. To reuse a current agent, set `AZURE_EXISTING_AGENT_ID` to its **`name:version`** and verify its model deployment and tools. Existing browser thread cookies start a new conversation after migration.

The app's managed identity needs **Foundry User** (formerly Azure AI User) on the project or a parent scope. Bicep assigns this role for new and existing project paths. For existing projects, also configure any required Search connections, embedding deployment, and Search data/index-management roles; provisioning skips those resources. BYO storage requires the corresponding storage data permissions. Review permissions before deployment rather than granting broad ownership to the runtime.

To customize the model deployments, you can set the following environment variables:

### Using a different chat model

Change the agent model format (either OpenAI or Microsoft):

```shell
azd env set AZURE_AI_AGENT_MODEL_FORMAT OpenAI
```

Change the agent model name:

```shell
azd env set AZURE_AI_AGENT_MODEL_NAME gpt-5.4-mini
azd env set AZURE_AI_AGENT_DEPLOYMENT_NAME gpt-5.4-mini
```

Set the version of the agent model:

```shell
azd env set AZURE_AI_AGENT_MODEL_VERSION 2026-03-17
```

### Setting models, capacity, and deployment SKU

By default, the setup hooks request 80 chat-model capacity units and 50 embedding-model capacity units. Token-per-minute and request-per-minute mappings are model-specific; do not assume that one unit always means 1,000 tokens per minute. Only chat quota is checked during azd location selection; the setup hooks also validate configured deployments. Model token pricing and quota mappings differ from the old default. Review the selected model's pricing, access, and quota before provisioning.

Change the agent deployment capacity units:

```shell
azd env set AZURE_AI_AGENT_DEPLOYMENT_CAPACITY 50
```

The verified chat deployment SKU is `GlobalStandard`. Check availability before changing it:

```shell
azd env set AZURE_AI_AGENT_DEPLOYMENT_SKU GlobalStandard
```

Change the default capacity (in thousands of tokens per minute) of the embeddings deployment:

```shell
azd env set AZURE_AI_EMBED_DEPLOYMENT_CAPACITY 50
```

Change the SKU of the embeddings deployment:

```shell
azd env set AZURE_AI_EMBED_DEPLOYMENT_SKU GlobalStandard
