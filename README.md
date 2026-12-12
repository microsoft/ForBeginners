
<div style="background: linear-gradient(90deg, #4C1D95 0%, #1E40AF 25%, #0EA5E9 50%, #06B6D4 75%, #87CEEB 100%); padding: 20px 20px; border-radius: 10px; margin: 20px 0;">
  <h1 style="color: white; text-align: center; margin: 0; font-size: 2em; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">
    For Beginners: An AZD Project
  </h1>
  <p style="color: white; text-align: center; margin: 0 0 0 0; font-size: 1em; opacity: 0.9;">
   A customized "Getting Started with AI Agents" template for learners
  </p>
</div>



> [!IMPORTANT]
>
> **This repository is a learning sandbox, not a production-ready solution.** Review the prerequisites, costs and security settings before deploying. Please search existing issues before reporting bugs; report security concerns privately as described in [SECURITY.md](SECURITY.md).

## For Beginners: Template

This project contains setup scripts and a customised version of the [get-started-with-ai-agents](https://github.com/Azure-Samples/get-started-with-ai-agents/tree/main) starter template for Microsoft Foundry. The deployable project is in `.azd-setup/`, not the repository root.

Use this repository to explore an existing application, its infrastructure and its workshop customisations. For a structured introduction with guided exercises, follow [AZD for Beginners](https://github.com/microsoft/AZD-for-beginners).

Our objectives are: 

1. Create scripts to customize the base template for our 1P workshops (with Skillable)
1. Maintain a customized template for reuse in our {AZD/Models}-For-Beginners curricula
1. Maintain event-specific branches that freeze stable versions for a given workshop.

Note that this means the version of the template here may be different from the base starter template in terms of the default configuration used.

_We encourage the community to fork and extend this repository for their own Microsoft Foundry workshops or learning journeys, and to file issues with bugs or feedback._

## AZD For Beginners: Workshop

Not familiar with [AZD templates](https://learn.microsoft.com/azure/developer/azure-developer-cli/azd-templates?tabs=csharp)? Explore the new [AZD For Beginners](https://github.com/microsoft/azd-for-beginners) curriculum for a step-by-step introduction to the [Azure Developer CLI](https://aka.ms/azd) and fundamentals of AZD templates.

This project powers the [eight-module AZD for AI Developers workshop](https://github.com/microsoft/AZD-for-beginners/blob/main/workshop/README.md). Think of this template as a _learning sandbox_: explore its files, check its configuration, and then customise it for your own data and scenario.

**Learn more about azd:** ForBeginners supplies the sandbox template; [AZD for Beginners](https://github.com/microsoft/AZD-for-beginners) supplies the full, structured, hands-on course. Start with [Chapter 1: Foundation](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-01-foundation/README.md), or use the [local workshop guide](docs/index.md) to choose a topic.

## Template baseline and validation

The checked-in template identifies its upstream baseline as `get-started-with-ai-agents` 1.0.4. Workshop defaults and sample data intentionally differ from upstream. Regenerating from upstream `main` can introduce a newer SDK or template architecture; it is not an in-place update procedure.

Read [the setup and deployment guide](scripts/README.md) before running scripts. The template declares azd >= 1.14.0; the separate, newer [Foundry extension workflow](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-02-ai-development/microsoft-foundry-integration.md) requires azd >= 1.37.0. Installing that extension is not required by this template's existing Container Apps service.

See [the validation report](VALIDATION_REPORT.md) for completed checks and remaining limitations. The repository includes a read-only PR validation workflow and a manual Pages publishing workflow; a maintainer must switch Pages from the legacy `gh-pages` source to GitHub Actions before using the latter.

## Related Resources

1. [Azure Developer CLI](https://learn.microsoft.com/azure/developer/azure-developer-cli/) - documentation & reference
1. [Awesome AZD](https://aka.ms/awesome-azd) - template gallery for Azure
1. [AI App Templates](https://ai.azure.com/templates) - curated for Microsoft Foundry
1. [AZD for Beginners](https://github.com/microsoft/AZD-for-beginners) - the full, structured, hands-on azd course
1. [Workshop wrap-up and next steps](https://github.com/microsoft/AZD-for-beginners/blob/main/workshop/docs/instructions/7-Wrap-up.md) - continue learning after using this sandbox



## Contributing

This project welcomes contributions and suggestions.  Most contributions require you to agree to a
Contributor License Agreement (CLA) declaring that you have the right to, and actually do, grant us
the rights to use your contribution. For details, visit https://cla.opensource.microsoft.com.

When you submit a pull request, a CLA bot will automatically determine whether you need to provide
a CLA and decorate the PR appropriately (e.g., status check, comment). Simply follow the instructions
provided by the bot. You will only need to do this once across all repos using our CLA.

This project has adopted the [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/).
For more information see the [Code of Conduct FAQ](https://opensource.microsoft.com/codeofconduct/faq/) or
contact [opencode@microsoft.com](mailto:opencode@microsoft.com) with any additional questions or comments.

## Trademarks

This project may contain trademarks or logos for projects, products, or services. Authorized use of Microsoft 
