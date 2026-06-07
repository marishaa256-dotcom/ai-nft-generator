"""Trait combination engine with rarity weighting."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Any

from ai_nft_generator.core.config import Trait


@dataclass
class TraitCombination:
    """A single NFT's trait combination."""

    token_id: int
    traits: dict[str, str]  # trait_name -> option_value
    prompts: list[str]  # prompt fragments for each trait
    rarity_score: float = 0.0

    def to_attributes(self) -> list[dict[str, str]]:
        """Convert to metadata attributes format."""
        return [
            {"trait_type": name, "value": value}
            for name, value in self.traits.items()
        ]


class TraitEngine:
    """Generate trait combinations with rarity weighting."""

    def __init__(self, traits: list[Trait], seed: int | None = None):
        self.traits = traits
        self.rng = random.Random(seed)
        self._generated: set[tuple[str, ...]] = set()

    def generate_combination(self, token_id: int) -> TraitCombination:
        """Generate a unique trait combination for a token."""
        max_attempts = 1000
        for _ in range(max_attempts):
            traits = {}
            prompts = []
            key_parts = []

            for trait in self.traits:
                option = self._weighted_choice(trait)
                traits[trait.name] = option.value
                if option.prompt:
                    prompts.append(option.prompt)
                key_parts.append(f"{trait.name}:{option.value}")

            key = tuple(key_parts)
            if key not in self._generated:
                self._generated.add(key)
                return TraitCombination(
                    token_id=token_id,
                    traits=traits,
                    prompts=prompts,
                )

        # If all combinations exhausted, allow duplicates
        return self._generate_random(token_id)

    def _weighted_choice(self, trait: Trait):
        """Select option based on rarity weights."""
        weights = [opt.weight for opt in trait.options]
        return self.rng.choices(trait.options, weights=weights, k=1)[0]

    def _generate_random(self, token_id: int) -> TraitCombination:
        """Generate random combination (allows duplicates)."""
        traits = {}
        prompts = []
        for trait in self.traits:
            option = self._weighted_choice(trait)
            traits[trait.name] = option.value
            if option.prompt:
                prompts.append(option.prompt)
        return TraitCombination(token_id=token_id, traits=traits, prompts=prompts)

    def generate_collection(self, size: int, start_id: int = 1) -> list[TraitCombination]:
        """Generate trait combinations for entire collection."""
        self._generated.clear()
        return [self.generate_combination(start_id + i) for i in range(size)]

    def calculate_rarity_scores(self, combinations: list[TraitCombination]) -> list[TraitCombination]:
        """Calculate rarity scores for all combinations."""
        # Count occurrences of each trait value
        trait_counts: dict[str, dict[str, int]] = {}
        total = len(combinations)

        for combo in combinations:
            for trait_name, value in combo.traits.items():
                if trait_name not in trait_counts:
                    trait_counts[trait_name] = {}
                trait_counts[trait_name][value] = trait_counts[trait_name].get(value, 0) + 1

        # Calculate rarity score (sum of inverse frequencies)
        for combo in combinations:
            score = 0.0
            for trait_name, value in combo.traits.items():
                count = trait_counts.get(trait_name, {}).get(value, 1)
                score += total / count
            combo.rarity_score = round(score, 2)

        return combinations

    def get_rarity_ranking(self, combinations: list[TraitCombination]) -> list[TraitCombination]:
        """Sort combinations by rarity score (rarest first)."""
        return sorted(combinations, key=lambda c: c.rarity_score, reverse=True)

    def get_trait_distribution(self, combinations: list[TraitCombination]) -> dict[str, dict[str, int]]:
        """Get distribution of trait values across collection."""
        distribution: dict[str, dict[str, int]] = {}
        for combo in combinations:
            for trait_name, value in combo.traits.items():
                if trait_name not in distribution:
                    distribution[trait_name] = {}
                distribution[trait_name][value] = distribution[trait_name].get(value, 0) + 1
        return distribution
