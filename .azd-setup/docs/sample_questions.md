# Sample questions

By default, the agent uses File Search with files from `src/files/`. Optional Azure AI Search uses the precomputed product-text vectors in `src/api/data/embeddings.csv`; it does not index the customer JSON files. To enable the Azure AI Search resource, set the azd value before provisioning and follow the [deployment guide](deployment.md).

## File Search

- What features does the Alpine Explorer Tent include?
- What does the sample customer data say about previous camping-gear orders?
- Compare the TrailMaster X4 Tent with the Alpine Explorer Tent.
- What weather-protection details are listed for the Alpine Explorer Tent?
- What warranty information is provided for the TrailBlaze Hiking Pants?

## Foundry IQ (Azure AI Search)

These questions use product information included in the bundled Markdown vectors:

- What water-resistance features are listed for the TrailMaster X4 Tent?
- Compare the capacity and weather protection of the Alpine Explorer Tent and TrailMaster X4 Tent.
- What warranty information is provided for the TrailBlaze Hiking Pants?
- Which product details are given for the BaseCamp Folding Table?

