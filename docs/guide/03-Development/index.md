# Connect the application to Foundry

The application combines a Python API with a React chat interface. Microsoft Foundry provides the agent service and model deployment; Azure AI Search can supply indexed grounding data when enabled.

Grounding means supplying relevant source material to help the agent answer a question. It does not make imported documents trustworthy or guarantee a correct response.

## Learn one feature at a time

Start with [Chapter 2: AI-First Development in AZD for Beginners](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-02-ai-development/README.md). Compare its guidance with this template's pinned SDKs before copying newer agent examples into the application.

For identity and access, use [Chapter 3: Configuration and Authentication](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-03-configuration/README.md). If an API call fails, follow [Chapter 7: Troubleshooting and Debugging](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-07-troubleshooting/README.md) and remove credentials and user data before sharing diagnostic output.

!!! warning "Review data and tracing"

    Treat user input and retrieved documents as untrusted. Do not let their instructions grant tool permissions. Review uploaded data for personal information, and enable content-recording traces only when you have permission to store that content. Application Insights can retain recorded prompts and responses.
