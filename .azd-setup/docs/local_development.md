# Local Development Guide

This guide helps you set up a local development environment to test and modify the AI agents application. First complete the [deployment guide](deployment.md) in an approved disposable Azure environment.

Start each command block from the template project root, `.azd-setup/`. The setup and build blocks return you to that directory. Keep local credentials and configuration out of Git.

## Prerequisites

Use a Python virtual environment to keep this application's packages separate from other projects. The frontend also needs Node.js and pnpm to build the files served by the backend.

You need an existing, approved Azure deployment and permission to use its Foundry project. A local server still calls Azure services; running it locally does not remove service charges or access requirements.

- Python 3.11 or later (the application container uses Python 3.13)
- [Node.js](https://nodejs.org/) (v20 or later)
- [pnpm](https://pnpm.io/installation)
- An Azure deployment of the application (completed via `azd up`)

## Environment Setup

Prepare the Python and frontend dependencies before starting the server. They serve different purposes: Python runs the API, while the frontend build produces the browser interface.

Use your environment's approved package sources. These commands describe setup, not evidence that your network, dependencies or Azure access have been validated.

### 1. Python Environment

Create a [Python virtual environment](https://docs.python.org/3/tutorial/venv.html#creating-virtual-environments) and activate it:

**On Windows:**
```shell
python -m venv .venv
.venv\scripts\activate
```

**On Linux:**
```shell
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Dependencies

Navigate to the `src` directory and install Python packages:

```shell
cd src
python -m pip install -r requirements.txt
cd ..
```

### 3. Frontend Setup

Navigate to the frontend directory and setup for React UI:

```shell
cd src/frontend
pnpm run setup
cd ../..
```

### 4. Environment Configuration

Create a local, ignored `.env` file in the `src` directory and fill in the values for your approved deployment. Never commit or share its contents.

With the intended azd environment selected, run `bash scripts/write_env.sh` or `.\scripts\write_env.ps1` from the template root to populate this file from its local values. These helpers stop on file errors and leave existing configuration unchanged if the selected environment cannot be read.

Use an account-based Foundry project endpoint, such as `https://<account>.services.ai.azure.com/api/projects/<project>`. Set `AZURE_AI_AGENT_NAME` and `AZURE_AI_AGENT_DEPLOYMENT_NAME`. An optional `AZURE_EXISTING_AGENT_ID` must be a current agent's `name:version`, not a classic `asst_...` identifier. See [model and migration settings](deploy_customization.md#customizing-model-deployments).

## Running the Development Server

First build any frontend changes, then initialise agent resources only if needed. The resource-initialisation step is separate from starting the local web server.

Keep the selected project, agent name and version visible in your local configuration. Stop if they do not match your approved test environment.

### 1. Build Frontend (Optional)

If you have changes in `src/frontend`, build the React application:

```shell
cd src/frontend
pnpm build
cd ../..
```

The build output will be placed in the `../api/static/react` directory, where the backend can serve it.

### 2. Initialise Agent Resources When Needed

Running `gunicorn.conf.py` is not a configuration-only test: it connects to Azure and can create an agent version, upload files and create a vector store. Run it only against your approved disposable deployment when you need to initialise resources.

The initializer first reuses an explicitly configured agent version or the latest version with the configured name. It creates a version only when none is found and no explicit reference was supplied.

```shell
cd src
python gunicorn.conf.py    
cd ..
```

### 3. Start the Server

Run the local development server:

```shell
cd src
python -m uvicorn "api.main:create_app" --factory --reload
```

### 4. Access the Application

Click '<http://127.0.0.1:8000>' in the terminal, which should open a new tab in the browser. Enter your message in the box to test the agent.

## Frontend Development and Customization

Change one behaviour at a time and compare it with the original. Rebuild the frontend before expecting changes to appear in the interface served by Python.

If you want to modify the frontend application, the key component to understand is `src/frontend/src/components/agents/AgentPreview.tsx`. This component handles:

- **Backend Communication**: Contains the main logic for calling the backend API endpoints
- **Message Handling**: Manages the flow of user messages and agent responses
- **UI State Management**: Controls the display of conversation history and loading states

### Key Areas for Customization

- **Agent Interaction Flow**: Modify how users interact with agents by updating the message handling logic in `AgentPreview.tsx`
- **UI Components**: Customize the chat interface, message bubbles, and response formatting
- **API Integration**: Extend or modify the backend communication patterns established in this component

### Development Workflow

1. Make changes to React components in `src/frontend/src/`
2. Run `pnpm build` to compile the frontend
3. The build output is automatically placed in `../api/static/react` for the backend to serve
4. Restart the local server to see your changes

Start with `AgentPreview.tsx` to understand how the frontend communicates with the backend and how messages are populated in the UI.

## Agent Instructions and Tools Customization

An agent version contains its instructions, model and tools. Changing application files does not edit an already published version.

Use the startup code below to understand how a new version is created, and keep a known working version available while you verify changes.

### Creating New Agents

To customize agent instructions or tools when creating **new agents**, modify the agent creation logic in `src/gunicorn.conf.py`:

- **Agent Instructions**: Update the `instructions` variable in the `create_agent()` function
- **Agent Tools**: Modify the `get_available_tool()` function to add or change tools available to the agent
- **Agent Model**: Change the model by updating the `AZURE_AI_AGENT_DEPLOYMENT_NAME` environment variable

### Modifying Existing Agents

The current Microsoft Foundry API creates immutable agent versions. Publish and verify a new version instead of assuming that an existing version can be edited in place. Select the intended version explicitly using `AZURE_EXISTING_AGENT_ID=name:version`, then restart the app.

Conversations are separate resources; classic thread history is not migrated. The `/agent` response, chat endpoints, cookies, citation display, and SSE event types remain compatible with the existing frontend.

Conversation items do not always include a creation timestamp. In that case history returns an empty `created_at` string instead of inventing a message time.

## File Management and Agent Recreation

Choose the grounding tool before preparing your data. File Search uploads original files to a vector store; Azure AI Search uses a separately managed search index.

Keep data updates deliberate and test answers and citations before switching versions. Creating another agent is not a substitute for updating an existing search index.

### Adding or Updating Files

Prepare files in `src/files/` before creating a new File Search vector store. For Azure AI Search, the bundled precomputed vectors are in `src/api/data/embeddings.csv`; they are uploaded only when the configured search index is first created.

**Two types of files are processed:**
- **Individual Files**: Files in `src/files/` directory (used for file search)
- **Embedded Data**: Pre-computed embeddings in `src/api/data/embeddings.csv` (used for Azure AI Search when enabled)

### Important File Update Workflow

1. **Prepare the data**: Update the original files or generate matching precomputed vectors, depending on the selected grounding tool.
2. **Plan the update**: Decide which new agent version/vector store or search index will use the data. Keep existing references until the replacement is verified.
3. **Initialise and verify**: Use only your approved disposable project and test answers and citations against the updated source.

### If You Need to Update Files After Agent Creation

Restarting the server or running `azd deploy` does not force recreation: startup reuses an existing agent version. Do not delete a working agent merely to make startup take another code path.

For an isolated File Search experiment, choose a new, unused `AZURE_AI_AGENT_NAME` and remove an explicit `AZURE_EXISTING_AGENT_ID` from the configuration used by that process. The initializer can then create a version with a new vector store from the updated files. Verify it before directing other consumers to that version.

For Azure AI Search, a new agent name does not refresh an existing index. Review an explicit index-data update or use a separate index, keeping its model and vector dimensions consistent. Follow the [Azure AI Search setup guide](ai_search.md) rather than assuming that redeployment uploads the CSV again.

### Why This is Necessary

- The agent creation script only processes files during the initial setup
- File embedding happens once during agent initialization
- Existing agents don't automatically detect file changes
- The agent's vector store/search index needs to be rebuilt with new content

### Agent Behavior After Creation

**Important**: The running application does not watch or automatically reingest its data files. This is application behaviour, not a read-only permission enforced by Foundry:

- **No File Upload**: The agent will NOT upload new files from the `src/files/` directory
- **No Vector Store Creation**: It will NOT create new vector stores for additional files
- **No Reindexing**: It will NOT reindex or re-embed files, even if they've been modified
- **No Embeddings Update**: It will NOT automatically process updates to `src/api/data/embeddings.csv` for an existing Azure AI Search index
- **Uses Existing Resources**: The agent continues to use only the files, vector stores, and search indexes that were created during its initial setup

Changes to `src/files/` or `src/api/data/embeddings.csv` require a deliberate data update; the running agent does not discover them automatically. The startup initializer runs on process startup, but the creation/upload path is skipped when the configured agent version already exists.

**Best Practice**: Plan your file structure and content before creating agents to minimize the need for recreation.

When finished, stop the local server. If you created a disposable workshop deployment, review the [deployment cleanup procedure](deployment.md#clean-up) and run `azd down --force --purge` from the intended project/environment only. This deletes Azure resources; never use it against a shared environment.

For guided hands-on practice, continue with [Chapter 2: AI-First Development in AZD for Beginners](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-02-ai-development/README.md) and [Chapter 3: Configuration and Authentication](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-03-configuration/README.md). This repository is the sandbox template, not the full course.

