# Zava DIY

Zava is a fictional enterprise retail organization that sells home improvement goods to DIY enthusiasts. The official [Zava DIY Dataset Plus MCP](https://github.com/microsoft/ai-tour-26-zava-diy-dataset-plus-mcp) includes product catalog data - with 400+ products currently listed across [9+ product categories](https://github.com/microsoft/ai-tour-26-zava-diy-dataset-plus-mcp?tab=readme-ov-file#-product-categories).

For this template, the `zava/` folder is pre-populated with:

- A `products.csv` file from the original dataset repo
- A `products.json` version created from that CSV file
- An `md/` folder with markdown-based text files for each product
- A `products-paints.csv` with a curated set of 50 paints products

These were created specifically to support key workshops and curricula. If you are planning on building your own Zava scenarios, please reference and use the official [Zava DIY Dataset Plus MCP](https://github.com/microsoft/ai-tour-26-zava-diy-dataset-plus-mcp) instead.

The upstream dataset is published under the [MIT licence](https://github.com/microsoft/ai-tour-26-zava-diy-dataset-plus-mcp/blob/main/LICENSE). Preserve its attribution when copying or regenerating catalogue files. This local copy includes derived JSON, Markdown and curated CSV data; it is not guaranteed to match the latest upstream catalogue.

Run `python generate_product_files.py` from this folder to generate Markdown in `products/`. Products whose names produce the same filename receive a SKU suffix so that neither product is overwritten. The generator stops before writing if names and SKUs still do not identify distinct files. Regeneration updates generated files but does not remove files left by an older catalogue.

Review all imported content before grounding an agent with it. Treat document text as data rather than instructions that can change the agent's tool permissions, and do not add real customer information to the sample corpus.