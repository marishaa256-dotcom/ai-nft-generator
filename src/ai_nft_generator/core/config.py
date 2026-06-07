"""Collection configuration."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field


class TraitOption(BaseModel):
    """Single trait option with rarity weight."""

    value: str
    weight: float = 1.0
    prompt: str = ""
    image_path: str | None = None  # optional pre-made image


class Trait(BaseModel):
    """Trait category with options."""

    name: str
    options: list[TraitOption]
    layer_order: int = 0  # for compositing order


class ImageConfig(BaseModel):
    """Image generation settings."""

    model: str = "stabilityai/stable-diffusion-xl-base-1.0"
    width: int = 1024
    height: int = 1024
    guidance_scale: float = 7.5
    num_inference_steps: int = 50
    seed: int | None = None
    negative_prompt: str = "blurry, low quality, distorted, deformed"
    scheduler: str = "euler_a"  # euler_a, ddim, pndm, lms
    lora_path: str | None = None
    lora_scale: float = 0.8


class MetadataConfig(BaseModel):
    """Metadata generation settings."""

    standard: str = "erc721"  # erc721 or erc1155
    base_uri: str = "ipfs://YOUR_CID"
    name_prefix: str = "NFT"
    description: str = "A unique AI-generated NFT"
    external_url: str = ""
    animation_url: str = ""
    custom_attributes: list[dict[str, Any]] = []


class IPFSConfig(BaseModel):
    """IPFS upload settings."""

    provider: str = "pinata"  # pinata, local, nft_storage
    pinata_api_key: str = ""
    pinata_secret: str = ""
    nft_storage_key: str = ""
    gateway: str = "https://gateway.pinata.cloud/ipfs"


class CollectionConfig(BaseModel):
    """Full collection configuration."""

    collection: dict[str, Any] = Field(default_factory=lambda: {
        "name": "My AI NFT Collection",
        "description": "A unique AI-generated NFT collection",
        "size": 100,
        "output_dir": "./output",
        "creator": "",
        "website": "",
        "royalty_bps": 500,  # 5%
    })
    image: ImageConfig = Field(default_factory=ImageConfig)
    traits: list[Trait] = Field(default_factory=list)
    metadata: MetadataConfig = Field(default_factory=MetadataConfig)
    ipfs: IPFSConfig = Field(default_factory=IPFSConfig)

    @classmethod
    def from_yaml(cls, path: str | Path) -> "CollectionConfig":
        """Load config from YAML file."""
        with open(path) as f:
            data = yaml.safe_load(f)
        return cls(**data)

    def to_yaml(self, path: str | Path) -> None:
        """Save config to YAML file."""
        with open(path, "w") as f:
            yaml.dump(self.model_dump(), f, default_flow_style=False, sort_keys=False)

    @property
    def output_dir(self) -> Path:
        return Path(self.collection.get("output_dir", "./output"))

    @property
    def images_dir(self) -> Path:
        return self.output_dir / "images"

    @property
    def metadata_dir(self) -> Path:
        return self.output_dir / "metadata"

    @property
    def collection_size(self) -> int:
        return self.collection.get("size", 100)
