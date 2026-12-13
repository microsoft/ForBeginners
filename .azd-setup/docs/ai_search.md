

# Foundry IQ (Azure AI Search) setup guide

## How this template selects grounding

The app uses File Search by default. Setting `USE_AZURE_AI_SEARCH_SERVICE` to `true` enables the optional Azure AI Search resource during provisioning. At runtime, the app selects the Azure AI Search tool when `AZURE_AI_SEARCH_INDEX_NAME` is configured; it requires a matching Azure AI Search connection in the Foundry project and fails explicitly if that connection is missing.

The agent requests vector-semantic hybrid retrieval. The service uses the template's Basic SKU, one replica, and one partition. The infrastructure module currently sets `semanticSearch` to `disabled`, so do not assume that the semantic-ranker Free plan is enabled. Microsoft documents a monthly allowance of 1,000 requests for the Free plan; after that allowance, semantic-ranking requests return an error unless the service uses the paid Standard plan. Check the deployed service's current setting and pricing before relying on semantic ranking.

Provisioning the search service and calling the embedding deployment can incur charges. The semantic-ranker allowance does not make the Azure AI Search service or embedding requests free.

## Data and indexing

File Search ingests the files in `src/files/` when the app creates a new agent version. Azure AI Search instead uses the precomputed vectors in `src/api/data/embeddings.csv`. The app uploads that CSV only when it creates the configured index; `azd deploy` does not re-create an existing index or refresh its documents.

The bundled CSV contains `token`, `embedding`, and `title` fields. Its vectors use `text-embedding-3-small` with 100 dimensions. Keep the embedding model, deployment, and vector dimensions consistent when you prepare a different index.

To generate a CSV for your own dataset, the `SearchIndexManager` helper in `src/api/search_index_manager.py` reads Markdown files in the input directory and writes those three fields. Its optional preprocessing requires NLTK and prepared sentence-tokenizer data; it does not download packages or tokenizer data automatically. Generating embeddings calls Azure and can incur charges. See the current [Foundry embeddings guidance](https://learn.microsoft.com/azure/foundry/openai/how-to/embeddings) before changing the model or dimensions.

## Enable Azure AI Search

Set the azd environment value before provisioning, then preview and review the resources and costs using the [deployment guide](deployment.md):

```shell
azd env set USE_AZURE_AI_SEARCH_SERVICE true
azd provision --preview
```

The default index name is `index_sample`. The app also needs the matching project connection and the configured embedding deployment. See Microsoft's current guide to [connecting an Azure AI Search index to a Foundry agent](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/ai-search).
