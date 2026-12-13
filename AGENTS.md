# Instructions for coding agents

- Read the root `README.md` and the relevant `CONTRIBUTING.md`, `SECURITY.md`, and project documentation before changing repository content.
- Treat this repository as a learner-facing For Beginners sandbox. Keep explanations accurate, welcoming, accessible, and clear to readers who are new to the topic.
- The deployable application is in `.azd-setup/`; `scripts/` customizes or regenerates it. Read `scripts/README.md` before changing or running those scripts.
- For Microsoft Foundry changes, verify current product names, SDKs, API patterns, model versions, deployment SKUs, regions, and retirement dates against Microsoft Learn and the companion AZD for Beginners course. Do not present classic threads/runs or classic assistant IDs as current APIs.
- Check commands and environment-variable names against the checked-in `azure.yaml`, Bicep, scripts, and current CLI help. Explain cost, preview, scope, and cleanup risks before documenting resource changes or destructive commands.
- Validate documentation links and build the MkDocs site with `python -m mkdocs build --strict` when dependencies are available. Run focused tests for any code or script changes.
- Keep credentials, private package-index URLs, and generated validation reports out of tracked files and public pull request content. Preserve public registry locations in lockfiles.
