<div align="center">

# 🎨 AI NFT Generator

**Generate NFT collections with AI — from text prompts to on-chain metadata.**

[![License: MIT](https://img.shields.io/badge/License-MIT-purple.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Live Demo](https://img.shields.io/badge/demo-live-purple.svg)](https://marishaa256-dotcom.github.io/ai-nft-generator/)

[Features](#features) · [Quick Start](#quick-start) · [Trait System](#trait-system) · [Commands](#commands) · [Architecture](#architecture)

</div>

---

## Features

| Feature | Description |
|---------|-------------|
| 🎨 **AI Image Gen** | Stable Diffusion XL + SD 1.5 + LoRA support |
| 🎲 **Trait Rarity** | Weighted rarity per option, no-duplicate generation |
| 📋 **Metadata** | ERC-721 & ERC-1155, OpenSea compatible |
| ☁️ **IPFS Upload** | Pinata & NFT.Storage, auto CID update |
| 📊 **Rarity Scoring** | Rank every NFT by trait rarity |
| ⚡ **Batch Gen** | 1K–10K collections, resume support |
| 🖼️ **Preview Grid** | Auto-generated collection preview |
| 📦 **Export** | ZIP export for easy distribution |

## Quick Start

```bash
# Install
pip install ai-nft-generator

# Create collection
ai-nft init my-collection --size 1000 --model stabilityai/stable-diffusion-xl-base-1.0

# Edit config (add traits, adjust settings)
vim my-collection/config.yaml

# Generate
ai-nft generate --config my-collection/config.yaml

# Build metadata
ai-nft metadata --config my-collection/config.yaml

# Upload to IPFS
ai-nft upload --config my-collection/config.yaml --provider pinata

# Check rarity
ai-nft rarity --config my-collection/config.yaml
```

## Trait System

Traits define the building blocks of each NFT. Rarity weights control how common each option is:

```yaml
traits:
  - name: "Background"
    options:
      - value: "Blue Sky"
        weight: 30        # 30% chance — common
        prompt: "blue sky background with clouds"
      - value: "Galaxy"
        weight: 10        # 10% chance — uncommon
        prompt: "deep space galaxy background"
      - value: "Solid Gold"
        weight: 3         # 3% chance — rare
        prompt: "shimmering gold metallic background"
```

The engine generates unique combinations with no duplicates across your entire collection.

## Commands

| Command | Description |
|---------|-------------|
| `ai-nft init` | Create new collection config |
| `ai-nft generate` | Generate images from traits |
| `ai-nft metadata` | Build ERC-721/1155 JSON files |
| `ai-nft upload` | Upload images + metadata to IPFS |
| `ai-nft rarity` | Calculate & display rarity rankings |
| `ai-nft preview` | Generate preview grid image |
| `ai-nft validate` | Check collection integrity |
| `ai-nft export` | Export collection as ZIP |

## Metadata Format

**ERC-721:**
```json
{
  "name": "NFT #1",
  "description": "A unique AI-generated NFT",
  "image": "ipfs://Qm.../1.png",
  "attributes": [
    {"trait_type": "Background", "value": "Galaxy"},
    {"trait_type": "Character", "value": "Robot"},
    {"trait_type": "Rarity Score", "display_type": "number", "value": 87.5}
  ]
}
```

**ERC-1155** adds `properties.files` for media references.

## Configuration

Full config reference:

```yaml
collection:
  name: "My Collection"
  description: "..."
  size: 1000
  output_dir: "./output"
  royalty_bps: 500          # 5% royalty

image:
  model: "stabilityai/stable-diffusion-xl-base-1.0"
  width: 1024
  height: 1024
  guidance_scale: 7.5
  num_inference_steps: 50
  seed: null                # null = random
  scheduler: "euler_a"      # euler_a, ddim, pndm
  lora_path: null           # optional LoRA weights
  lora_scale: 0.8

traits:
  - name: "Category"
    options:
      - value: "Value"
        weight: 10
        prompt: "description for AI"

metadata:
  standard: "erc721"        # or "erc1155"
  base_uri: "ipfs://CID"
  name_prefix: "NFT"
  description: "..."

ipfs:
  provider: "pinata"        # or "nft_storage"
  pinata_api_key: "${PINATA_API_KEY}"
  pinata_secret: "${PINATA_SECRET}"
```

## Architecture

```
┌─────────────────────────────────────────────┐
│              CLI (Click + Rich)              │
├─────────┬─────────┬─────────┬───────────────┤
│ Image   │ Trait   │ Metadata│ IPFS          │
│ Gen     │ Engine  │ Builder │ Uploader      │
│ (SD/XL) │ (Rarity)│ (ERC721)│ (Pinata)      │
├─────────┴─────────┴─────────┴───────────────┤
│         Collection Manager (state)          │
└─────────────────────────────────────────────┘
```

## Docker

```bash
docker build -t ai-nft-generator -f docker/Dockerfile .
docker run --gpus all -v ./collections:/app/collections ai-nft-generator \
  generate --config /app/collections/my-collection/config.yaml
```

## Examples

See [`examples/`](examples/) for sample collection configs:
- [`ape-collection`](examples/ape-collection/) — AI Apes with 5 trait categories

## License

MIT — see [LICENSE](LICENSE) for details.

---

<div align="center">
<strong>Build your NFT collection with AI.</strong>
<br><br>
<a href="https://marishaa256-dotcom.github.io/ai-nft-generator/">Live Demo</a> ·
<a href="https://github.com/marishaa256-dotcom/ai-nft-generator">GitHub</a>
</div>
