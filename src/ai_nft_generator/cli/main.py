"""CLI entry point."""

from __future__ import annotations

import sys
from pathlib import Path

import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.table import Table

console = Console()


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """🎨 AI NFT Generator — Generate NFT collections with AI."""
    pass


@cli.command()
@click.argument("name")
@click.option("--size", "-s", default=100, help="Collection size")
@click.option("--model", "-m", default="stabilityai/stable-diffusion-xl-base-1.0", help="SD model")
@click.option("--width", default=1024, help="Image width")
@click.option("--height", default=1024, help="Image height")
def init(name: str, size: int, model: str, width: int, height: int):
    """Create a new collection config."""
    import yaml
    from ai_nft_generator.core.config import CollectionConfig

    config_path = Path(name)
    config_path.mkdir(parents=True, exist_ok=True)

    config = CollectionConfig(
        collection={
            "name": name.replace("-", " ").title(),
            "description": f"AI-generated NFT collection: {name}",
            "size": size,
            "output_dir": str(config_path / "output"),
        },
        image={"model": model, "width": width, "height": height},
    )
    config.to_yaml(config_path / "config.yaml")

    console.print(f"[green]✓[/] Created collection config at {config_path}/config.yaml")
    console.print(f"  Edit the config file to add traits, then run:")
    console.print(f"  [cyan]ai-nft generate --config {config_path}/config.yaml[/]")


@cli.command()
@click.option("--config", "-c", required=True, help="Config YAML path")
@click.option("--count", "-n", default=None, type=int, help="Number of images (overrides config)")
@click.option("--base-prompt", "-p", default="", help="Base prompt prepended to trait prompts")
@click.option("--resume", is_flag=True, help="Resume from last state")
def generate(config: str, count: int | None, base_prompt: str, resume: bool):
    """Generate images from config."""
    from ai_nft_generator.core.config import CollectionConfig
    from ai_nft_generator.core.collection import CollectionManager
    from ai_nft_generator.traits.engine import TraitEngine
    from ai_nft_generator.generators.image_gen import ImageGenerator

    cfg = CollectionConfig.from_yaml(config)
    size = count or cfg.collection_size
    manager = CollectionManager(cfg.output_dir)

    if resume:
        state = manager.load_state()
        if state:
            console.print(f"[yellow]↻[/] Resuming from image {state.generated_images}")
            start_id = state.generated_images + 1
        else:
            start_id = 1
    else:
        manager.init_collection(config, size)
        start_id = 1

    # Generate trait combinations
    console.print(f"[cyan]Generating {size} trait combinations...[/]")
    engine = TraitEngine(cfg.traits, seed=cfg.image.seed)
    combinations = engine.generate_collection(size, start_id)

    # Calculate rarity
    combinations = engine.calculate_rarity_scores(combinations)

    # Save trait data
    import json
    trait_data = [
        {"token_id": c.token_id, "traits": c.traits, "rarity_score": c.rarity_score}
        for c in combinations
    ]
    with open(cfg.output_dir / "traits.json", "w") as f:
        json.dump(trait_data, f, indent=2)

    # Generate images
    console.print(f"[cyan]Loading AI model: {cfg.image.model}[/]")
    gen = ImageGenerator(cfg.image)

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("{task.completed}/{task.total}"),
        console=console,
    ) as progress:
        task = progress.add_task("Generating images...", total=len(combinations))

        def on_progress(current, total, token_id):
            progress.update(task, advance=1)
            state = manager.load_state()
            if state:
                state.generated_images = token_id
                manager.save_state(state)

        gen.generate_batch(
            combinations,
            base_prompt=base_prompt,
            output_dir=cfg.images_dir,
            callback=on_progress,
        )

    gen.cleanup()
    console.print(f"[green]✓[/] Generated {size} images in {cfg.images_dir}")


@cli.command()
@click.option("--config", "-c", required=True, help="Config YAML path")
def metadata(config: str):
    """Build metadata JSON files."""
    import json
    from ai_nft_generator.core.config import CollectionConfig
    from ai_nft_generator.metadata.builder import MetadataBuilder
    from ai_nft_generator.traits.engine import TraitCombination

    cfg = CollectionConfig.from_yaml(config)
    builder = MetadataBuilder(cfg.metadata)

    # Load trait data
    traits_file = cfg.output_dir / "traits.json"
    if not traits_file.exists():
        console.print("[red]✗[/] traits.json not found. Run 'generate' first.")
        sys.exit(1)

    with open(traits_file) as f:
        trait_data = json.load(f)

    combinations = [
        TraitCombination(
            token_id=t["token_id"],
            traits=t["traits"],
            prompts=[],
            rarity_score=t.get("rarity_score", 0),
        )
        for t in trait_data
    ]

    metadata_list = builder.build_collection(combinations)
    paths = builder.save_metadata(metadata_list, cfg.metadata_dir)
    builder.save_combined_metadata(metadata_list, cfg.metadata_dir)

    console.print(f"[green]✓[/] Built {len(paths)} metadata files in {cfg.metadata_dir}")


@cli.command()
@click.option("--config", "-c", required=True, help="Config YAML path")
@click.option("--provider", "-p", default="pinata", help="IPFS provider (pinata, nft_storage)")
def upload(config: str, provider: str):
    """Upload collection to IPFS."""
    from ai_nft_generator.core.config import CollectionConfig
    from ai_nft_generator.core.collection import CollectionManager
    from ai_nft_generator.ipfs.uploader import IPFSUploader

    cfg = CollectionConfig.from_yaml(config)
    cfg.ipfs.provider = provider
    manager = CollectionManager(cfg.output_dir)

    uploader = IPFSUploader(cfg.ipfs)

    console.print("[cyan]Uploading images...[/]")
    images_cid = uploader.upload_directory(cfg.images_dir, f"{cfg.collection['name']}-images")
    console.print(f"[green]✓[/] Images CID: {images_cid}")

    # Update metadata URIs
    uploader._update_metadata_uris(cfg.metadata_dir, images_cid)

    console.print("[cyan]Uploading metadata...[/]")
    metadata_cid = uploader.upload_directory(cfg.metadata_dir, f"{cfg.collection['name']}-metadata")
    console.print(f"[green]✓[/] Metadata CID: {metadata_cid}")

    # Update state
    state = manager.load_state()
    if state:
        state.uploaded_images = True
        state.uploaded_metadata = True
        state.images_cid = images_cid
        state.metadata_cid = metadata_cid
        manager.save_state(state)

    console.print("[green]✓ Collection uploaded![/]")
    console.print(f"  Images:  {images_cid}")
    console.print(f"  Metadata: {metadata_cid}")
    console.print(f"  Base URI: {metadata_cid}")

    uploader.close()


@cli.command()
@click.option("--config", "-c", required=True, help="Config YAML path")
def rarity(config: str):
    """Calculate and display rarity scores."""
    import json
    from ai_nft_generator.core.config import CollectionConfig

    cfg = CollectionConfig.from_yaml(config)
    traits_file = cfg.output_dir / "traits.json"

    if not traits_file.exists():
        console.print("[red]✗[/] traits.json not found. Run 'generate' first.")
        sys.exit(1)

    with open(traits_file) as f:
        trait_data = json.load(f)

    # Sort by rarity
    sorted_traits = sorted(trait_data, key=lambda t: t.get("rarity_score", 0), reverse=True)

    table = Table(title="Rarity Rankings (Top 20)")
    table.add_column("Rank", style="cyan")
    table.add_column("Token ID", style="white")
    table.add_column("Rarity Score", style="green")
    table.add_column("Traits", style="dim")

    for i, t in enumerate(sorted_traits[:20], 1):
        traits_str = ", ".join(f"{k}: {v}" for k, v in t["traits"].items())
        table.add_row(str(i), str(t["token_id"]), f"{t['rarity_score']:.2f}", traits_str)

    console.print(table)


@cli.command()
@click.option("--config", "-c", required=True, help="Config YAML path")
def preview(config: str):
    """Generate preview grid image."""
    from ai_nft_generator.core.config import CollectionConfig
    from ai_nft_generator.generators.image_gen import ImageGenerator
    from PIL import Image as PILImage

    cfg = CollectionConfig.from_yaml(config)
    images_dir = cfg.images_dir

    if not images_dir.exists():
        console.print("[red]✗[/] Images directory not found.")
        sys.exit(1)

    # Load first 16 images
    image_files = sorted(images_dir.glob("*.png"))[:16]
    if not image_files:
        console.print("[red]✗[/] No images found.")
        sys.exit(1)

    images = [PILImage.open(f) for f in image_files]
    gen = ImageGenerator(cfg.image)
    grid = gen.create_preview_grid(images, cols=4)

    preview_path = cfg.output_dir / "preview.png"
    grid.save(preview_path)
    console.print(f"[green]✓[/] Preview saved to {preview_path}")


@cli.command()
@click.option("--config", "-c", required=True, help="Config YAML path")
def validate(config: str):
    """Validate collection integrity."""
    from ai_nft_generator.core.config import CollectionConfig
    from ai_nft_generator.core.collection import CollectionManager

    cfg = CollectionConfig.from_yaml(config)
    manager = CollectionManager(cfg.output_dir)
    errors = manager.validate()

    if errors:
        console.print("[red]Validation errors:[/]")
        for err in errors:
            console.print(f"  [red]✗[/] {err}")
    else:
        console.print("[green]✓ Collection is valid![/]")

    # Show progress
    progress = manager.get_progress()
    console.print(f"Progress: {progress}")


@cli.command()
@click.option("--config", "-c", required=True, help="Config YAML path")
def export(config: str):
    """Export collection as ZIP."""
    from ai_nft_generator.core.config import CollectionConfig
    from ai_nft_generator.core.collection import CollectionManager

    cfg = CollectionConfig.from_yaml(config)
    manager = CollectionManager(cfg.output_dir)

    zip_path = manager.export_zip()
    console.print(f"[green]✓[/] Exported to {zip_path}")


if __name__ == "__main__":
    cli()
