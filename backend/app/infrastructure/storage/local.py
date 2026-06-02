"""Local filesystem implementation of object storage for MVP."""

import os
from pathlib import Path

import aiofiles

from app.core.config import get_settings
from app.infrastructure.storage.base import ObjectStorageService


class LocalStorageService(ObjectStorageService):
    """Stores files on the local filesystem."""

    def __init__(self, base_dir: str | None = None):
        self.base_dir = Path(base_dir or get_settings().storage_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)

    async def upload_file(self, file_content: bytes, destination_key: str, content_type: str) -> str:
        """Upload file content to local storage."""
        file_path = self.base_dir / destination_key
        # Ensure parent directories exist
        file_path.parent.mkdir(parents=True, exist_ok=True)

        async with aiofiles.open(file_path, "wb") as f:
            await f.write(file_content)

        return str(file_path)

    async def get_file(self, key: str) -> bytes:
        """Retrieve file content from local storage."""
        file_path = self.base_dir / key
        if not file_path.exists():
            raise FileNotFoundError(f"File {key} not found in storage.")

        async with aiofiles.open(file_path, "rb") as f:
            return await f.read()

    async def delete_file(self, key: str) -> None:
        """Delete a file from local storage."""
        file_path = self.base_dir / key
        if file_path.exists():
            os.remove(file_path)

def get_storage_service() -> ObjectStorageService:
    """Dependency provider for the storage service."""
    return LocalStorageService()
