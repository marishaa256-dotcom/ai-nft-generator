"""Collection state management."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass
class CollectionState:
    """Track collection generation progress."""

    config_path: str
    total_supply: int
    generated_images: int = 0
    generated_metadata: int = 0
    uploaded_images: bool = False
    uploaded_metadata: bool = False
    images_cid: str = ""
    metadata_cid: str = ""
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def to_dict(self) -> dict[str, Any]:
        return {
            "config_path": self.config_path,
            "total_supply": self.total_supply,
            "generated_images": self.generated_images,
            "generated_metadata": self.generated_metadata,
            "uploaded_images": self.uploaded_images,
            "uploaded_metadata": self.uploaded_metadata,
            "images_cid": self.images_cid,
            "metadata_cid": self.metadata_cid,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "CollectionState":
        return cls(**data)


class CollectionManager:
    """Manage NFT collection lifecycle."""

    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.state_file = output_dir / ".collection_state.json"

    def init_collection(self, config_path: str, total_supply: int) -> CollectionState:
        """Initialize a new collection."""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        (self.output_dir / "images").mkdir(exist_ok=True)
        (self.output_dir / "metadata").mkdir(exist_ok=True)

        state = CollectionState(
            config_path=config_path,
            total_supply=total_supply,
        )
        self.save_state(state)
        return state

    def load_state(self) -> CollectionState | None:
        """Load collection state from disk."""
        if not self.state_file.exists():
            return None
        with open(self.state_file) as f:
            return CollectionState.from_dict(json.load(f))

    def save_state(self, state: CollectionState) -> None:
        """Save collection state to disk."""
        state.updated_at = datetime.utcnow().isoformat()
        with open(self.state_file, "w") as f:
            json.dump(state.to_dict(), f, indent=2)

    def get_progress(self) -> dict[str, Any]:
        """Get collection progress summary."""
        state = self.load_state()
        if not state:
            return {"status": "not_initialized"}

        images_count = len(list((self.output_dir / "images").glob("*.png")))
        metadata_count = len(list((self.output_dir / "metadata").glob("*.json")))

        return {
            "status": "in_progress" if images_count < state.total_supply else "complete",
            "total": state.total_supply,
            "images": images_count,
            "metadata": metadata_count,
            "uploaded_images": state.uploaded_images,
            "uploaded_metadata": state.uploaded_metadata,
            "images_cid": state.images_cid,
            "metadata_cid": state.metadata_cid,
        }

    def validate(self) -> list[str]:
        """Validate collection integrity."""
        errors = []
        state = self.load_state()
        if not state:
            return ["Collection not initialized"]

        images_dir = self.output_dir / "images"
        metadata_dir = self.output_dir / "metadata"

        # Check image count
        image_files = sorted(images_dir.glob("*.png"))
        if len(image_files) != state.total_supply:
            errors.append(f"Expected {state.total_supply} images, found {len(image_files)}")

        # Check metadata count
        metadata_files = sorted(metadata_dir.glob("*.json"))
        json_files = [f for f in metadata_files if not f.name.startswith("_")]
        if len(json_files) != state.total_supply:
            errors.append(f"Expected {state.total_supply} metadata files, found {len(json_files)}")

        # Check image-metadata correspondence
        image_ids = {int(f.stem) for f in image_files}
        metadata_ids = {int(f.stem) for f in json_files}
        missing_images = metadata_ids - image_ids
        missing_metadata = image_ids - metadata_ids
        if missing_images:
            errors.append(f"Missing images for tokens: {sorted(missing_images)[:10]}...")
        if missing_metadata:
            errors.append(f"Missing metadata for tokens: {sorted(missing_metadata)[:10]}...")

        return errors

    def export_zip(self, output_path: Path | None = None) -> Path:
        """Export collection as ZIP."""
        import zipfile

        if output_path is None:
            output_path = self.output_dir.parent / f"{self.output_dir.name}.zip"

        with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for file_path in self.output_dir.rglob("*"):
                if file_path.is_file() and not file_path.name.startswith("."):
                    zf.write(file_path, file_path.relative_to(self.output_dir))

        return output_path
