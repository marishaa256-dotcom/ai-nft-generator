"""Unit tests for config."""

import pytest
import tempfile
from pathlib import Path
from ai_nft_generator.core.config import CollectionConfig, Trait, TraitOption


def test_config_defaults():
    config = CollectionConfig()
    assert config.collection["name"] == "My AI NFT Collection"
    assert config.image.width == 1024
    assert config.metadata.standard == "erc721"


def test_config_yaml_roundtrip():
    config = CollectionConfig(
        collection={"name": "Test", "size": 50},
        traits=[
            Trait(name="Color", options=[
                TraitOption(value="Red", weight=50),
                TraitOption(value="Blue", weight=50),
            ]),
        ],
    )

    with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False) as f:
        path = Path(f.name)

    config.to_yaml(path)
    loaded = CollectionConfig.from_yaml(path)

    assert loaded.collection["name"] == "Test"
    assert loaded.collection["size"] == 50
    assert len(loaded.traits) == 1
    assert loaded.traits[0].name == "Color"

    path.unlink()


def test_config_output_dirs():
    config = CollectionConfig(collection={"output_dir": "/tmp/test"})
    assert config.output_dir == Path("/tmp/test")
    assert config.images_dir == Path("/tmp/test/images")
    assert config.metadata_dir == Path("/tmp/test/metadata")
