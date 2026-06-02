"""Abstract base for object storage."""

from typing import Protocol


class ObjectStorageService(Protocol):
    """Protocol for securely storing and retrieving files."""

    async def upload_file(self, file_content: bytes, destination_key: str, content_type: str) -> str:
        """Upload a file to storage and return its key or URI."""
        ...

    async def get_file(self, key: str) -> bytes:
        """Retrieve a file's content by key."""
        ...

    async def delete_file(self, key: str) -> None:
        """Delete a file from storage."""
        ...
