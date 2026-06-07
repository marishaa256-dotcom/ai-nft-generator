"""IPFS upload via Pinata."""

from __future__ import annotations

import json
from pathlib import Path

import httpx

from ai_nft_generator.core.config import IPFSConfig


class IPFSUploader:
    """Upload files to IPFS via Pinata."""

    def __init__(self, config: IPFSConfig):
        self.config = config
        self.client = httpx.Client(timeout=120)

    def upload_file(self, file_path: Path, name: str | None = None) -> str:
        """Upload a single file to IPFS."""
        if self.config.provider == "pinata":
            return self._pinata_upload_file(file_path, name)
        elif self.config.provider == "nft_storage":
            return self._nft_storage_upload(file_path)
        else:
            raise ValueError(f"Unknown provider: {self.config.provider}")

    def upload_directory(self, dir_path: Path, name: str | None = None) -> str:
        """Upload a directory to IPFS (returns CID)."""
        if self.config.provider == "pinata":
            return self._pinata_upload_directory(dir_path, name)
        else:
            raise ValueError(f"Directory upload not supported for {self.config.provider}")

    def _pinata_upload_file(self, file_path: Path, name: str | None = None) -> str:
        """Upload file to Pinata."""
        url = "https://api.pinata.cloud/pinning/pinFileToIPFS"
        headers = {
            "pinata_api_key": self.config.pinata_api_key,
            "pinata_secret_api_key": self.config.pinata_secret,
        }

        with open(file_path, "rb") as f:
            files = {"file": (name or file_path.name, f)}
            resp = self.client.post(url, headers=headers, files=files)
            resp.raise_for_status()
            data = resp.json()
            return f"ipfs://{data['IpfsHash']}"

    def _pinata_upload_directory(self, dir_path: Path, name: str | None = None) -> str:
        """Upload directory to Pinata."""
        url = "https://api.pinata.cloud/pinning/pinFileToIPFS"
        headers = {
            "pinata_api_key": self.config.pinata_api_key,
            "pinata_secret_api_key": self.config.pinata_secret,
        }

        files = []
        for file_path in sorted(dir_path.iterdir()):
            if file_path.is_file():
                files.append(("file", (file_path.name, open(file_path, "rb"))))

        try:
            # Pinata uses pinataMetadata for directory name
            metadata = json.dumps({"name": name or dir_path.name})
            resp = self.client.post(
                url,
                headers=headers,
                files=files,
                data={"pinataMetadata": metadata},
            )
            resp.raise_for_status()
            data = resp.json()
            return f"ipfs://{data['IpfsHash']}"
        finally:
            for _, (_, f) in files:
                f.close()

    def _nft_storage_upload(self, file_path: Path) -> str:
        """Upload to NFT.Storage."""
        url = "https://api.nft.storage/upload"
        headers = {"Authorization": f"Bearer {self.config.nft_storage_key}"}

        with open(file_path, "rb") as f:
            resp = self.client.post(url, headers=headers, content=f.read())
            resp.raise_for_status()
            data = resp.json()
            return f"ipfs://{data['value']['cid']}"

    def upload_collection(
        self,
        images_dir: Path,
        metadata_dir: Path,
        collection_name: str = "nft-collection",
    ) -> dict[str, str]:
        """Upload both images and metadata directories."""
        result = {}

        # Upload images
        print(f"Uploading images from {images_dir}...")
        images_cid = self.upload_directory(images_dir, f"{collection_name}-images")
        result["images_cid"] = images_cid
        print(f"Images CID: {images_cid}")

        # Update metadata with image CID
        self._update_metadata_uris(metadata_dir, images_cid)

        # Upload metadata
        print(f"Uploading metadata from {metadata_dir}...")
        metadata_cid = self.upload_directory(metadata_dir, f"{collection_name}-metadata")
        result["metadata_cid"] = metadata_cid
        print(f"Metadata CID: {metadata_cid}")

        return result

    def _update_metadata_uris(self, metadata_dir: Path, images_cid: str) -> None:
        """Update image URIs in metadata files with IPFS CID."""
        for json_file in metadata_dir.glob("*.json"):
            if json_file.name.startswith("_"):
                continue
            with open(json_file) as f:
                metadata = json.load(f)

            # Update image URL
            old_uri = metadata.get("image", "")
            filename = old_uri.split("/")[-1]
            metadata["image"] = f"{images_cid}/{filename}"

            # Update properties.files for ERC-1155
            if "properties" in metadata and "files" in metadata["properties"]:
                for file_info in metadata["properties"]["files"]:
                    file_info["uri"] = f"{images_cid}/{filename}"

            with open(json_file, "w") as f:
                json.dump(metadata, f, indent=2)

    def get_gateway_url(self, ipfs_uri: str) -> str:
        """Convert IPFS URI to gateway URL."""
        cid = ipfs_uri.replace("ipfs://", "")
        return f"{self.config.gateway}/{cid}"

    def close(self) -> None:
        """Close HTTP client."""
        self.client.close()
