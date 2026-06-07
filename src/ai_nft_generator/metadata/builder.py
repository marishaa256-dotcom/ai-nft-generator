"""NFT metadata builder for ERC-721 and ERC-1155."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ai_nft_generator.core.config import MetadataConfig
from ai_nft_generator.traits.engine import TraitCombination


class MetadataBuilder:
    """Build OpenSea-compatible NFT metadata."""

    def __init__(self, config: MetadataConfig):
        self.config = config

    def build_single(
        self,
        combo: TraitCombination,
        image_cid: str | None = None,
    ) -> dict[str, Any]:
        """Build metadata for a single NFT."""
        name = f"{self.config.name_prefix} #{combo.token_id}"

        # Image URL
        if image_cid:
            image_url = f"{image_cid}/{combo.token_id}.png"
        else:
            image_url = f"{self.config.base_uri}/{combo.token_id}.png"

        # Attributes
        attributes = combo.to_attributes()

        # Add custom attributes
        for attr in self.config.custom_attributes:
            attributes.append(attr)

        # Add rarity score
        if combo.rarity_score > 0:
            attributes.append({
                "trait_type": "Rarity Score",
                "display_type": "number",
                "value": combo.rarity_score,
            })

        metadata = {
            "name": name,
            "description": self.config.description,
            "image": image_url,
            "attributes": attributes,
        }

        # ERC-721 specific
        if self.config.standard == "erc721":
            if self.config.external_url:
                metadata["external_url"] = self.config.external_url

        # ERC-1155 specific
        if self.config.standard == "erc1155":
            metadata["properties"] = {
                "files": [{"uri": image_url, "type": "image/png"}],
                "category": "image",
            }

        # Animation URL (for audio/video NFTs)
        if self.config.animation_url:
            metadata["animation_url"] = self.config.animation_url

        return metadata

    def build_collection(
        self,
        combinations: list[TraitCombination],
        image_cids: dict[int, str] | None = None,
    ) -> list[dict[str, Any]]:
        """Build metadata for entire collection."""
        metadata_list = []
        for combo in combinations:
            cid = image_cids.get(combo.token_id) if image_cids else None
            metadata = self.build_single(combo, cid)
            metadata_list.append(metadata)
        return metadata_list

    def save_metadata(
        self,
        metadata_list: list[dict[str, Any]],
        output_dir: Path,
    ) -> list[Path]:
        """Save metadata JSON files to disk."""
        output_dir.mkdir(parents=True, exist_ok=True)
        paths = []
        for metadata in metadata_list:
            token_id = int(metadata["name"].split("#")[-1].strip())
            path = output_dir / f"{token_id}.json"
            with open(path, "w") as f:
                json.dump(metadata, f, indent=2)
            paths.append(path)
        return paths

    def save_combined_metadata(
        self,
        metadata_list: list[dict[str, Any]],
        output_dir: Path,
    ) -> Path:
        """Save all metadata in a single file (for bulk upload)."""
        output_dir.mkdir(parents=True, exist_ok=True)
        path = output_dir / "_metadata.json"
        with open(path, "w") as f:
            json.dump(metadata_list, f, indent=2)
        return path

    def update_base_uri(self, new_uri: str) -> None:
        """Update base URI (after IPFS upload)."""
        self.config.base_uri = new_uri

    def validate_metadata(self, metadata: dict[str, Any]) -> list[str]:
        """Validate metadata format."""
        errors = []

        if "name" not in metadata:
            errors.append("Missing 'name' field")
        if "description" not in metadata:
            errors.append("Missing 'description' field")
        if "image" not in metadata:
            errors.append("Missing 'image' field")
        if "attributes" not in metadata:
            errors.append("Missing 'attributes' field")
        elif not isinstance(metadata["attributes"], list):
            errors.append("'attributes' must be a list")

        for attr in metadata.get("attributes", []):
            if "trait_type" not in attr:
                errors.append(f"Attribute missing 'trait_type': {attr}")
            if "value" not in attr:
                errors.append(f"Attribute missing 'value': {attr}")

        return errors
