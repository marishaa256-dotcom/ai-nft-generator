     1|# 🎨 AI NFT Generator

> **Live Demo:** https://marishaa256-dotcom.github.io/ai-nft-generator/
     2|
     3|Generate NFT collections with AI — from text prompts to on-chain metadata.
     4|
     5|## Features
     6|
     7|- **AI Image Generation** — Stable Diffusion pipeline (SDXL, SD 1.5, custom models)
     8|- **Trait System** — Define rarity weights per trait, auto-generate combinations
     9|- **Metadata Builder** — ERC-721 & ERC-1155 compatible JSON metadata
    10|- **IPFS Upload** — Pinata integration for decentralized storage
    11|- **Collection Manager** — Organize, preview, and manage full collections
    12|- **Rarity Scoring** — Calculate trait rarity scores and rankings
    13|- **Batch Processing** — Generate 1K-10K collections efficiently
    14|- **OpenSea Compatible** — Metadata format works out-of-the-box
    15|
    16|## Quick Start
    17|
    18|```bash
    19|# Install
    20|pip install ai-nft-generator
    21|
    22|# Create a collection config
    23|ai-nft init my-collection
    24|
    25|# Generate images from prompts
    26|ai-nft generate --config my-collection/config.yaml --count 100
    27|
    28|# Build metadata
    29|ai-nft metadata --config my-collection/config.yaml
    30|
    31|# Upload to IPFS
    32|ai-nft upload --config my-collection/config.yaml --provider pinata
    33|
    34|# Check rarity
    35|ai-nft rarity --config my-collection/config.yaml
    36|```
    37|
    38|## Architecture
    39|
    40|```
    41|┌─────────────────────────────────────────────────────┐
    42|│                    CLI (Click)                        │
    43|├──────────┬──────────┬──────────┬────────────────────┤
    44|│ Image    │ Metadata │ IPFS     │ Trait              │
    45|│ Generator│ Builder  │ Upload   │ Engine             │
    46|│ (SD/XL)  │ (ERC721) │ (Pinata) │ (Rarity)           │
    47|├──────────┴──────────┴──────────┴────────────────────┤
    48|│              Collection Manager                       │
    49|│         (config, state, previews)                    │
    50|└─────────────────────────────────────────────────────┘
    51|```
    52|
    53|## Configuration
    54|
    55|```yaml
    56|# config.yaml
    57|collection:
    58|  name: "My AI Collection"
    59|  description: "A unique AI-generated NFT collection"
    60|  size: 1000
    61|  output_dir: "./output"
    62|
    63|image:
    64|  model: "stabilityai/stable-diffusion-xl-base-1.0"
    65|  width: 1024
    66|  height: 1024
    67|  guidance_scale: 7.5
    68|  num_inference_steps: 50
    69|  seed: null  # null = random
    70|
    71|traits:
    72|  - name: "Background"
    73|    options:
    74|      - value: "Blue Sky"
    75|        weight: 30
    76|        prompt: "blue sky background with clouds"
    77|      - value: "Sunset"
    78|        weight: 20
    79|        prompt: "orange sunset gradient background"
    80|      - value: "Galaxy"
    81|        weight: 10
    82|        prompt: "deep space galaxy background with stars"
    83|  - name: "Character"
    84|    options:
    85|      - value: "Robot"
    86|        weight: 25
    87|        prompt: "friendly robot character"
    88|      - value: "Alien"
    89|        weight: 15
    90|        prompt: "cute alien character"
    91|
    92|metadata:
    93|  standard: "erc721"  # or "erc1155"
    94|  base_uri: "ipfs://YOUR_CID"
    95|  attributes:
    96|    - name: "Rarity Score"
    97|      display_type: "number"
    98|
    99|ipfs:
   100|  provider: "pinata"
   101|  pinata_api_key: "${PINATA_API_KEY}"
   102|  pinata_secret: "${PINATA_SECRET}"
   103|```
   104|
   105|## Trait System
   106|
   107|Traits define the building blocks of each NFT. Each trait has:
   108|- **Name**: Category (Background, Character, Accessory, etc.)
   109|- **Options**: Possible values with rarity weights
   110|- **Prompt**: AI prompt fragment for image generation
   111|
   112|Rarity weights control how common each option is:
   113|```
   114|weight: 30 = 30% chance
   115|weight: 10 = 10% chance
   116|weight: 1  = 1% chance (rare)
   117|```
   118|
   119|## Metadata Format
   120|
   121|### ERC-721
   122|```json
   123|{
   124|  "name": "NFT #1",
   125|  "description": "A unique AI-generated NFT",
   126|  "image": "ipfs://Qm.../1.png",
   127|  "attributes": [
   128|    {"trait_type": "Background", "value": "Galaxy"},
   129|    {"trait_type": "Character", "value": "Robot"},
   130|    {"trait_type": "Rarity Score", "display_type": "number", "value": 87.5}
   131|  ]
   132|}
   133|```
   134|
   135|### ERC-1155
   136|```json
   137|{
   138|  "name": "NFT #1",
   139|  "description": "A unique AI-generated NFT",
   140|  "image": "ipfs://Qm.../1.png",
   141|  "attributes": [...],
   142|  "properties": {
   143|    "files": [{"uri": "ipfs://Qm.../1.png", "type": "image/png"}]
   144|  }
   145|}
   146|```
   147|
   148|## Commands
   149|
   150|| Command | Description |
   151||---------|-------------|
   152|| `ai-nft init` | Create new collection config |
   153|| `ai-nft generate` | Generate images from config |
   154|| `ai-nft metadata` | Build metadata JSON files |
   155|| `ai-nft upload` | Upload to IPFS (Pinata/local) |
   156|| `ai-nft rarity` | Calculate rarity scores |
   157|| `ai-nft preview` | Generate preview grid image |
   158|| `ai-nft validate` | Validate collection integrity |
   159|| `ai-nft export` | Export collection as ZIP |
   160|
   161|## License
   162|
   163|MIT
   164|