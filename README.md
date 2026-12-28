[![Project Status: Active – The project has reached a stable, usable state and is being actively developed.](https://www.repostatus.org/badges/latest/active.svg)](https://www.repostatus.org/#active) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT) [![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python)](https://www.python.org/) ![Jupyter](https://img.shields.io/badge/Jupyter-F37626?logo=jupyter&logoColor=white) [![Ask DeepWiki](https://img.shields.io/badge/Ask-DeepWiki-blue)](https://deepwiki.com/tonyjurg/TF_Knowledge_Graph) <a href="https://github.com/annotation/text-fabric"><img src="logo/powered-by-text-fabric.png?v=4" alt="Powered by Text-Fabric" height="20"></a>

<img src="https://raw.githubusercontent.com/tonyjurg/TF_Knowledge_Graph/main/logo/tf-knowledge-graph-logo-small.png">

# Generating Text-Fabric Knowledge Graphs

This repository contains the following Jupyter Notebooks that can be used to create a JSON and/or an interactive visual representation of a Knowledge Graph representing a Text-Fabric dataset.

  -  [create knowledge graph.ipynb](create_knowledge_graph.ipynb): The basic notebook to generate the JSON Knowledge Graph.
  -  [generate_cytoscape_html.ipynb](generate_cytoscape_html.ipynb): This notebook adds x-y positions to the nodes and generates an interactive HTML file (cytoscape based).

# Diagram

This repository generates a knowledge graph from the Text-Fabric N1904 dataset with two main outputs. The general process is as follows:

```mermaid
flowchart TD
    TF[Text-Fabric Dataset]
    --> NB1[create_knowledge_graph.ipynb]
    --> JSON[n1904_knowledge_graph.json + elements.json]
    --> NB2[generate_cytoscape_html.ipynb]
    --> HTML[Interactive HTML Graph]
    --> Human[Interactive Visualization]

    NB2 --> POS[node_positions.json]
    JSON -.-> GPT[Custom GPT Grounding]

    click NB1 "https://github.com/tonyjurg/TF_Knowledge_Graph/blob/main/create_knowledge_graph.ipynb" "Open notebook: create_knowledge_graph.ipynb"
    click NB2 "https://github.com/tonyjurg/TF_Knowledge_Graph/blob/main/generate_cytoscape_html.ipynb" "Open notebook: generate_cytoscape_html.ipynb"
    click JSON "https://tonyjurg.github.io/TF_Knowledge_Graph/n1904_knowledge_graph.json" "Open JSON output"
    click HTML "https://tonyjurg.github.io/TF_Knowledge_Graph/n1904_graph_contextmenu.html" "Open interactive HTML graph"
    click POS "https://tonyjurg.github.io/TF_Knowledge_Graph/node_positions.json" "Open node positions JSON"
    click TF "https://centerblc.github.io/N1904/" "Open Text-Fabric N1904 dataset"
```

# The end result

The following screenshot shows the generated visual presentation of the Knowledge Graph for the [N1904-TF dataset](https://centerblc.github.io/N1904/). Click on the image to open the interactive view.

<a href="https://tonyjurg.github.io/TF_Knowledge_Graph/n1904_graph_contextmenu.html" target="_blank"><img src="visualized_knowledge_graph.png"></a>

# AI-assisted development

AI-assisted tools were initially used in a limited capacity to establish the repository, identify potential defects, suggest improvements to the original code, and assist in developing automated tests. The repository is now actively maintained and further developed with the assistance of OpenAI Codex. AI-assisted changes are subject to review and testing by the repository maintainer. Scholarly interpretation, methodological choices, design decisions, and final responsibility for the code remain with the human author.
