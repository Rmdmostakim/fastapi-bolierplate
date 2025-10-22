import os
from pathlib import Path
from config import env
from core.config import config

# Optional: S3/GCS clients can be added later
# import boto3
# from google.cloud import storage as gcs_storage

class StorageDisk:
    """Represents a single storage disk (local, s3, gcs)"""

    def __init__(self, disk_name: str):
        self.disk_name = disk_name
        self.driver = config(f"storage.disks.{disk_name}.driver", "local")

        if self.driver == "local":
            self.base_path = Path(config(f"storage.disks.{disk_name}.root", "./storage")).resolve()
            self.base_path.mkdir(parents=True, exist_ok=True)
        elif self.driver == "s3":
            # Initialize S3 client
            # self.client = boto3.client(...)
            pass
        elif self.driver == "gcs":
            # Initialize GCS client
            # self.client = gcs_storage.Client(...)
            pass
        else:
            raise ValueError(f"Unknown storage driver: {self.driver}")

    # -------------------------------
    # Store file-like object
    # -------------------------------
    def store(self, file, path: str):
        content = file.read()
        return self.put(path, content)

    # -------------------------------
    # Put bytes content
    # -------------------------------
    def put(self, path: str, content: bytes):
        if self.driver == "local":
            full_path = self.base_path / path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            with open(full_path, "wb") as f:
                f.write(content)
            return str(full_path)
        else:
            # TODO: implement S3/GCS
            raise NotImplementedError(f"{self.driver} driver not implemented")

    # -------------------------------
    # Get content
    # -------------------------------
    def get(self, path: str) -> bytes:
        if self.driver == "local":
            full_path = self.base_path / path
            if not full_path.exists():
                raise FileNotFoundError(f"{path} does not exist in storage")
            with open(full_path, "rb") as f:
                return f.read()
        else:
            raise NotImplementedError(f"{self.driver} driver not implemented")

    # -------------------------------
    # Delete file
    # -------------------------------
    def delete(self, path: str):
        if self.driver == "local":
            full_path = self.base_path / path
            if full_path.exists():
                full_path.unlink()
                return True
            return False
        else:
            raise NotImplementedError(f"{self.driver} driver not implemented")

    # -------------------------------
    # Check existence
    # -------------------------------
    def exists(self, path: str) -> bool:
        if self.driver == "local":
            return (self.base_path / path).exists()
        else:
            raise NotImplementedError(f"{self.driver} driver not implemented")


class StorageManager:
    """Laravel-like Storage facade"""

    def __init__(self):
        self.default_disk = config("storage.default", "local")
        self.disks_cache = {}

    # -------------------------------
    # Get default disk
    # -------------------------------
    def disk(self, disk_name: str = None) -> StorageDisk:
        disk_name = disk_name or self.default_disk

        if disk_name not in self.disks_cache:
            self.disks_cache[disk_name] = StorageDisk(disk_name)

        return self.disks_cache[disk_name]

    # Shortcut: use default disk directly
    def store(self, file, path: str):
        return self.disk().store(file, path)

    def put(self, path: str, content: bytes):
        return self.disk().put(path, content)

    def get(self, path: str) -> bytes:
        return self.disk().get(path)

    def delete(self, path: str):
        return self.disk().delete(path)

    def exists(self, path: str) -> bool:
        return self.disk().exists(path)


# Singleton instance like Laravel's Storage facade
Storage = StorageManager()
