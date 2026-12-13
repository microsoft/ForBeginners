# Changelog

## Unreleased

- Make both local environment writers stop on file errors and preserve configuration when the selected azd environment cannot be read.
- Stop the PowerShell credential helper when Azure CLI operations fail instead of reporting successful setup.
- Preserve products with colliding catalogue filenames and align mocked quota responses with the current model defaults.
- Include dataset and historical evaluation Python samples in the custom CodeQL configuration alongside the hidden application; applying this configuration to default setup still requires maintainer action.

- Clarify that ForBeginners is a sandbox and link its workshop pages to the structured AZD for Beginners course.
- Update current-product terminology, prerequisites, costs, cleanup and security guidance.
- Correct the MkDocs canonical URL, navigation and duplicate development requirement.
- Protect existing workshop templates during regeneration and retain local state when teardown fails or is ambiguous.
- Repair the additional-model customiser's path and Bicep block handling.
- Add isolated workshop-script regression tests and record validation limits separately.
- Enforce LF endings for Bash scripts and correct targeted shell-lint errors.
- Update the documentation packages to compatible versions that resolve the reviewed dependency advisories.
- Migrate the sandbox to versioned Foundry agents and conversations/Responses while retaining File Search and optional Azure AI Search; mark classic evaluation examples as unmigrated.
- Replace retiring chat defaults with GPT-5.4-mini `2026-03-17` and retain versioned small embeddings with matching 100-dimensional vectors; record the verified retirement dates and remaining live-validation limits.
- Align fixed Python runtime dependencies across both install paths and require Python 3.11 or later.
- Preserve upstream identity authentication during regeneration instead of enabling local key authentication.
- Update optional embedding-file generation to the current async OpenAI API without implicit tokenizer downloads, repair its offline tests and run them in backend CI.
- Preserve text and citation alignment across embedding batches; cover 2,001 records spanning two source files.
- Keep embedding chunks within their source document and avoid blocking the event loop during the Search delay.
- Replace two missing inherited pipeline examples with official azd guides and correct three Azure role-reference anchors.
- Correct internal guide links and data/infrastructure paths; distinguish live resource initialisation from offline configuration checks and remove forced agent-recreation claims.
- Refresh Markdown guidance for current Microsoft Foundry naming, SDKs, APIs, model defaults, Search paths, cleanup, and troubleshooting; clarify that inherited App Service and classic evaluation examples do not describe the deployed sample.
- Restore the empty Metric Washer catalog page and replace unsupported sample prompts with questions grounded in the included product data.
- Add root agent guidance for learner-focused documentation, current Foundry references, validation, and repository safety boundaries.
