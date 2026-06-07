"""Unit tests for metadata builder."""

import pytest
from ai_nft_generator.core.config import MetadataConfig
from ai_nft_generator.metadata.builder import MetadataBuilder
from ai_nft_generator.traits.engine import TraitCombination


@pytest.fixture
def builder():
    return MetadataBuilder(MetadataConfig(
        standard="erc721",
        base_uri="ipfs://test_cid",
        name_prefix="Test NFT",
        description="A test NFT",
    ))


def test_build_single(builder):
    combo = TraitCombination(
        token_id=1,
        traits={"Background": "Blue", "Character": "Robot"},
        prompts=["blue background", "robot character"],
    )
    metadata = builder.build_single(combo)

    assert metadata["name"] == "Test NFT #1"
    assert metadata["description"] == "A test NFT"
    assert "ipfs://test_cid/1.png" in metadata["image"]
    assert len(metadata["attributes"]) == 2


def test_build_with_rarity(builder):
    combo = TraitCombination(
        token_id=1,
        traits={"Color": "Red"},
        prompts=["red"],
        rarity_score=87.5,
    )
    metadata = builder.build_single(combo)

    rarity_attr = [a for a in metadata["attributes"] if a.get("trait_type") == "Rarity Score"]
    assert len(rarity_attr) == 1
    assert rarity_attr[0]["value"] == 87.5


def test_validate_metadata(builder):
    combo = TraitCombination(
        token_id=1,
        traits={"A": "B"},
        prompts=["test"],
    )
    metadata = builder.build_single(combo)
    errors = builder.validate_metadata(metadata)
    assert len(errors) == 0


def test_validate_missing_fields(builder):
    errors = builder.validate_metadata({})
    assert len(errors) >= 3  # missing name, description, image, attributes
