# Other features

## Tracing and monitoring

Tracing is optional. To enable the template's Azure Monitor tracing setting, set the azd value and redeploy the application:

```shell
azd env set ENABLE_AZURE_MONITOR_TRACING true
azd deploy
```

Use `azd show` to find the deployed resources. Application logs are available from the Container App's **Monitoring** > **Log stream** view in the Azure portal. Microsoft Foundry traces are available in the project's **Traces** view when the project is connected to Application Insights. Traces can contain prompts, responses, and other customer data; review access and retention before enabling them.

See Microsoft's current guide to [setting up tracing for agents in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup).

## Agent evaluation

The evaluation script, CI workflow, screenshots, and thread/run query inherited in this repository use the classic agent API. They have not been migrated or validated with the current `azure-ai-projects` 2.3.0 runtime. Do not treat those files as runnable examples for this app. The current application streams Responses API events and does not send the classic evaluation requests.

For current evaluation features, follow the [Microsoft Foundry evaluation guidance](https://learn.microsoft.com/azure/foundry/observability/how-to/cloud-evaluation-targets) and verify that the evaluator, model, and region are supported for your project. This repository does not include a validated evaluation workflow for the current API.

## AI Red Teaming Agent

Microsoft Foundry provides an [AI Red Teaming Agent](https://learn.microsoft.com/azure/foundry/concepts/ai-red-teaming-agent) and a current [cloud workflow guide](https://learn.microsoft.com/azure/foundry/how-to/develop/run-ai-red-teaming-cloud). The inherited script in `airedteaming/` has not been migrated or validated with this app's current agent API. Do not treat it as a tested safety assessment or as proof that the deployed application is secure.
