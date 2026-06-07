"""AI image generation using Stable Diffusion."""

from __future__ import annotations

import os
from pathlib import Path

import torch
from PIL import Image

from ai_nft_generator.core.config import ImageConfig
from ai_nft_generator.traits.engine import TraitCombination


class ImageGenerator:
    """Generate NFT images using Stable Diffusion."""

    def __init__(self, config: ImageConfig):
        self.config = config
        self.pipe = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.dtype = torch.float16 if self.device == "cuda" else torch.float32

    def load_model(self) -> None:
        """Load the Stable Diffusion model."""
        from diffusers import (
            StableDiffusionPipeline,
            StableDiffusionXLPipeline,
            EulerAncestralDiscreteScheduler,
            DDIMScheduler,
            PNDMScheduler,
        )

        model_id = self.config.model

        # Auto-detect SDXL vs SD1.5
        if "xl" in model_id.lower() or "sdxl" in model_id.lower():
            self.pipe = StableDiffusionXLPipeline.from_pretrained(
                model_id,
                torch_dtype=self.dtype,
                use_safetensors=True,
            )
        else:
            self.pipe = StableDiffusionPipeline.from_pretrained(
                model_id,
                torch_dtype=self.dtype,
                safety_checker=None,
            )

        # Set scheduler
        scheduler_map = {
            "euler_a": EulerAncestralDiscreteScheduler,
            "ddim": DDIMScheduler,
            "pndm": PNDMScheduler,
        }
        scheduler_cls = scheduler_map.get(self.config.scheduler, EulerAncestralDiscreteScheduler)
        self.pipe.scheduler = scheduler_cls.from_config(self.pipe.scheduler.config)

        # Load LoRA if specified
        if self.config.lora_path:
            self.pipe.load_lora_weights(
                self.config.lora_path,
                adapter_name="custom",
            )
            self.pipe.set_adapters(["custom"], adapter_weights=[self.config.lora_scale])

        self.pipe = self.pipe.to(self.device)

        # Enable memory optimizations
        if self.device == "cuda":
            self.pipe.enable_model_cpu_offload()

    def generate(
        self,
        prompt: str,
        negative_prompt: str | None = None,
        seed: int | None = None,
        width: int | None = None,
        height: int | None = None,
    ) -> Image.Image:
        """Generate a single image from prompt."""
        if self.pipe is None:
            self.load_model()

        # Set seed for reproducibility
        generator = None
        if seed is not None:
            generator = torch.Generator(device=self.device).manual_seed(seed)

        result = self.pipe(
            prompt=prompt,
            negative_prompt=negative_prompt or self.config.negative_prompt,
            width=width or self.config.width,
            height=height or self.config.height,
            guidance_scale=self.config.guidance_scale,
            num_inference_steps=self.config.num_inference_steps,
            generator=generator,
        )

        return result.images[0]

    def generate_from_traits(
        self,
        combo: TraitCombination,
        base_prompt: str = "",
        output_dir: Path | None = None,
    ) -> Image.Image:
        """Generate image from trait combination."""
        # Build prompt from traits
        trait_prompts = ", ".join(combo.prompts)
        full_prompt = f"{base_prompt}, {trait_prompts}" if base_prompt else trait_prompts

        # Use token_id as seed for reproducibility
        seed = self.config.seed
        if seed is not None:
            seed = seed + combo.token_id

        image = self.generate(
            prompt=full_prompt,
            seed=seed,
        )

        # Save if output_dir specified
        if output_dir:
            output_dir.mkdir(parents=True, exist_ok=True)
            image.save(output_dir / f"{combo.token_id}.png")

        return image

    def generate_batch(
        self,
        combinations: list[TraitCombination],
        base_prompt: str = "",
        output_dir: Path | None = None,
        callback=None,
    ) -> list[Image.Image]:
        """Generate images for entire collection."""
        images = []
        for i, combo in enumerate(combinations):
            image = self.generate_from_traits(combo, base_prompt, output_dir)
            images.append(image)
            if callback:
                callback(i + 1, len(combinations), combo.token_id)
        return images

    def create_preview_grid(
        self,
        images: list[Image.Image],
        cols: int = 4,
        thumb_size: int = 256,
    ) -> Image.Image:
        """Create a preview grid of generated images."""
        rows = (len(images) + cols - 1) // cols
        grid = Image.new("RGB", (cols * thumb_size, rows * thumb_size), (20, 20, 20))

        for i, img in enumerate(images):
            thumb = img.copy()
            thumb.thumbnail((thumb_size, thumb_size))
            x = (i % cols) * thumb_size
            y = (i // cols) * thumb_size
            grid.paste(thumb, (x, y))

        return grid

    def cleanup(self) -> None:
        """Free GPU memory."""
        if self.pipe is not None:
            del self.pipe
            self.pipe = None
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
