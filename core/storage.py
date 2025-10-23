import os
from pathlib import Path
from core.config import config

# Optional: S3/GCS clients can be added later
# import boto3
# from google.cloud import storage as gcs_storage

class StorageDisk:
    """Represents a single storage disk (local, s3, gcs)"""

    def __init__(self, disk_name: str):
        self.disk_name = disk_name
        self.driver = config(f"storage.{disk_name}.driver", "local")

        # Get root path or bucket prefix
        self.root = config(f"storage.{disk_name}.root", "")
        self.local_path = config("storage.local_path", "")

        if self.driver == "local":
            # Build absolute path
            base = Path("./storage/public")
            if self.local_path:
                base = base / self.local_path
            self.base_path = base.resolve()
            self.base_path.mkdir(parents=True, exist_ok=True)
            # Base URL for access
            self.base_url = f"/storage/public"
            if self.local_path:
                self.base_url += f"/{self.local_path}"
        elif self.driver == "s3":
            # S3 client placeholder
            self.bucket = config(f"storage.s3.bucket", "")
            self.base_url = f"https://{self.bucket}.s3.amazonaws.com"
            if self.local_path:
                self.base_url += f"/{self.local_path}"
        elif self.driver == "gcs":
            # GCS client placeholder
            self.bucket = config(f"storage.gcs.bucket", "")
            self.base_url = f"https://storage.googleapis.com/{self.bucket}"
            if self.local_path:
                self.base_url += f"/{self.local_path}"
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
        elif self.driver == "s3":
            import boto3
            s3_client = boto3.client(
                's3',
                aws_access_key_id=config("storage.s3.key"),
                aws_secret_access_key=config("storage.s3.secret"),
                region_name=config("storage.s3.region")
            )
            s3_path = f"{self.local_path}/{path}" if self.local_path else path
            s3_client.put_object(Bucket=self.bucket, Key=s3_path, Body=content)
            return f"https://{self.bucket}.s3.amazonaws.com/{s3_path}"

        elif self.driver == "gcs":
            from google.cloud import storage as gcs_storage
            gcs_client = gcs_storage.Client()
            bucket = gcs_client.bucket(self.bucket)
            gcs_path = f"{self.local_path}/{path}" if self.local_path else path
            blob = bucket.blob(gcs_path)
            blob.upload_from_string(content)
            return f"https://storage.googleapis.com/{self.bucket}/{gcs_path}"
        else:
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

    # -------------------------------
    # Get full URL
    # -------------------------------
    def url(self, path: str) -> str:
        return f"{self.base_url}/{path}" if path else self.base_url


class StorageManager:
    """Laravel-like Storage facade"""

    def __init__(self):
        self.default_disk = config("storage.default", "local")
        self.disks_cache = {}

    def disk(self, disk_name: str = None) -> StorageDisk:
        disk_name = disk_name or self.default_disk
        if disk_name not in self.disks_cache:
            self.disks_cache[disk_name] = StorageDisk(disk_name)
        return self.disks_cache[disk_name]

    # Shortcuts for default disk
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

    def url(self, path: str) -> str:
        return self.disk().url(path)


# Singleton instance like Laravel's Storage facade
Storage = StorageManager()
