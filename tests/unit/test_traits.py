"""Unit tests for trait engine."""

import pytest
from ai_nft_generator.core.config import Trait, TraitOption
from ai_nft_generator.traits.engine import TraitEngine


def test_trait_engine_generate():
    traits = [
        Trait(name="Background", options=[
            TraitOption(value="Blue", weight=50),
            TraitOption(value="Red", weight=50),
        ]),
        Trait(name="Character", options=[
            TraitOption(value="Robot", weight=70),
            TraitOption(value="Alien", weight=30),
        ]),
    ]
    engine = TraitEngine(traits, seed=42)
    combo = engine.generate_combination(1)

    assert combo.token_id == 1
    assert "Background" in combo.traits
    assert "Character" in combo.traits
    assert combo.traits["Background"] in ("Blue", "Red")
    assert combo.traits["Character"] in ("Robot", "Alien")


def test_trait_engine_unique():
    traits = [
        Trait(name="A", options=[
            TraitOption(value="1", weight=50),
            TraitOption(value="2", weight=50),
        ]),
        Trait(name="B", options=[
            TraitOption(value="X", weight=50),
            TraitOption(value="Y", weight=50),
        ]),
    ]
    engine = TraitEngine(traits, seed=42)
    combos = engine.generate_collection(4)

    # Should have 4 unique combinations (2*2=4 possible)
    keys = [tuple(sorted(c.traits.items())) for c in combos]
    assert len(set(keys)) == 4


def test_rarity_scores():
    traits = [
        Trait(name="Color", options=[
            TraitOption(value="Common", weight=90),
            TraitOption(value="Rare", weight=10),
        ]),
    ]
    engine = TraitEngine(traits, seed=42)
    combos = engine.generate_collection(100)
    combos = engine.calculate_rarity_scores(combo for combo in combos)

    # Rare items should have higher scores
    rare = [c for c in combos if c.traits["Color"] == "Rare"]
    common = [c for c in combos if c.traits["Color"] == "Common"]

    if rare and common:
        assert rare[0].rarity_score > common[0].rarity_score
