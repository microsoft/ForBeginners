

# Azure AI Search Setup Guide
## Overview
The Azure AI Search feature helps improve the responses from your application by combining the power of large language models (LLMs) with extra context retrieved from an external data source. Simply put, when you ask a question, the agent first searches through a set of relevant documents (stored as embeddings) and then uses this context to provide a more accurate and relevant response. If no relevant context is found, the agent returns the LLM response directly and informs customer that there is no relevant information in the documents.
This AI Search feature is optional and is disabled by default. If you prefer to use it, simply set the environment variable `USE_AZURE_AI_SEARCH_SERVICE` to `true`. Doing so will also trigger the deployment of Azure AI Search resources.

The current SDK attaches an `AzureAISearchTool` using the project's connection ID and index name, with vector-semantic hybrid retrieval. File Search remains the default when no search index is configured. A configured index without a matching Search connection is an error, not a silent fallback to different grounding data. The optional service uses the template's existing Basic SKU (one replica, one partition) and free semantic-search allowance; provisioning and embedding inference can incur charges.

## How does Azure AI Search works?
In our provided example, the application includes a sample dataset containing information about Contoso products. This data was split by 10 sentences, and each chunk of text was transformed into numerical representations called embeddings. These embeddings were created using OpenAI's `text-embedding-3-small` model with `dimensions=100`. The resulting embeddings file (`embeddings.csv`) is located in the `api/data` folder. The agent requires index, capable of both semantic and index search i.e. it can use LLM to search for context in the text fields as well as it can search by embedding vector similarity. The built index also must have the configured vectorizer, which will build the embedding when the agent will apply hybrid search. For search to provide the correct reference, the index must contain the field called "title" and optionally "url" to provide the link, however it is not shown in our sample as we have generated index using files located in `api/files` and there are no links available.


## If you want to use your own dataset
An embedding is a list of numbers that represents a piece of text. Use `SearchIndexManager` to group your Markdown sentences and generate a CSV file with `token`, `embedding` and `title` columns. Keep the model and vector dimensions consistent with your search index.

This optional preprocessing step needs NLTK and its sentence-tokenizer data prepared beforehand; they are not required to use the bundled vectors. The helper does not download packages or tokenizer data. See the [NLTK data instructions](https://www.nltk.org/data.html) and prepare data using your environment's approved process. Generating new embeddings calls Azure and can incur charges.

Run these examples from `src`, inside an asynchronous function. Begin with an authenticated asynchronous `AIProjectClient` named `project_client`, as described in the [local development guide](local_development.md), and choose the embedding model:

```python
from api.search_index_manager import SearchIndexManager
embedding_model = "text-embedding-3-small"
```

Next, supply your Search endpoint, authenticated credential and index name. Keep the example's 100 dimensions if you are using the template's small embedding model:

```python
settings = {
    "endpoint": search_endpoint,
    "credential": credential,
    "index_name": index_name,
    "dimensions": 100,
}
```

Finally, set `embedding_deployment_name` to your Azure deployment name, which can differ from the model name. Set `embedding_endpoint` to the embedding resource endpoint, not the Search endpoint. Choose an input directory containing `.md` files and an output CSV path:

```python
async with project_client.get_openai_client() as embedding_client:
    manager = SearchIndexManager(
        **settings, model=embedding_model,
        deployment_name=embedding_deployment_name,
        embedding_endpoint=embedding_endpoint, embed_api_key=None,
        embedding_client=embedding_client,
    )
    await manager.build_embeddings_file(
        input_directory=input_directory, output_file=output_file, sentences_per_embedding=10
    )
```

The helper uses the current [OpenAI embeddings API](https://learn.microsoft.com/azure/foundry/openai/how-to/embeddings). `sentences_per_embedding` must be positive; a larger value groups more sentences into each vector. `embed_api_key=None` leaves the Search vectorizer on managed identity, so ensure that its identity has the required access before using the index. Do not copy keys into this example.

## Deploying the Application with AI index search enabled
To deploy your application using the AI index search feature, set the following environment variables locally:
In power shell:
```
$env:USE_AZURE_AI_SEARCH_SERVICE="true"
$env:AZURE_AI_SEARCH_INDEX_NAME="index_sample"
$env:AZURE_AI_EMBED_DEPLOYMENT_NAME="text-embedding-3-small"
```

In bash:
```
export USE_AZURE_AI_SEARCH_SERVICE="true"
export AZURE_AI_SEARCH_INDEX_NAME="index_sample"
export AZURE_AI_EMBED_DEPLOYMENT_NAME="text-embedding-3-small"
```

In cmd:
```
set USE_AZURE_AI_SEARCH_SERVICE=true
set AZURE_AI_SEARCH_INDEX_NAME=index_sample
set AZURE_AI_EMBED_DEPLOYMENT_NAME=text-embedding-3-small
```

- `USE_AZURE_AI_SEARCH_SERVICE`: Enables or disables (default) index search.
- `AZURE_AI_SEARCH_INDEX_NAME`: The Azure Search Index the application will use.
- `AZURE_AI_EMBED_DEPLOYMENT_NAME`: The Azure embedding deployment used to create embeddings.

## Creating the Azure Search Index
 
To utilize index search, you must have an Azure search index. By default, the application uses `index_sample` as the index name. You can create an index either by following these official Azure [instructions](https://learn.microsoft.com/azure/ai-services/agents/how-to/tools/azure-ai-search?tabs=azurecli%2Cpython&pivots=overview-azure-ai-search), or programmatically with the provided helper methods:
```python
# Create Azure Search Index (if it does not yet exist)
await search_index_manager.create_index(raise_on_error=True)

# Upload embeddings to the index
await search_index_manager.upload_documents(embeddings_path)
```
**Important:** If you have already created the index before deploying your application, the system will skip this step and directly use your existing Azure Search Index. The parameter `vector_index_dimensions` is only required if dimension information was not already provided when initially constructing the `SearchIndexManager` object.
