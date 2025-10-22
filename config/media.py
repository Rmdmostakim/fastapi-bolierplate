from PIL import Image
from io import BytesIO
from pathlib import Path
from core.storage import Storage
import os

class MediaUploader:
    """
    Media upload helper for images.
    Automatically generates multiple sizes (small, tablet, medium, large)
    """

    def __init__(self, disk_name: str = None):
        self.disk = Storage.disk(disk_name)  # default disk if None
        self.sizes = {
            "small": (320, 240),
            "tablet": (768, 576),
            "medium": (1024, 768),
            "large": (1920, 1080)
        }

    def upload_image(self, file, path: str):
        """
        Uploads an image file and generates multiple sizes.
        - file: file-like object (UploadFile from FastAPI)
        - path: target path without extension, e.g., 'uploads/images/my_image'
        Returns a dict with keys = size names and values = file paths
        """
        image = Image.open(file)
        ext = image.format.lower()  # e.g., jpeg, png

        uploaded_paths = {}

        for size_name, (width, height) in self.sizes.items():
            # Resize image while keeping aspect ratio
            img_copy = image.copy()
            img_copy.thumbnail((width, height))
            buffer = BytesIO()
            img_copy.save(buffer, format=image.format)
            buffer.seek(0)

            # Build file path
            size_path = f"{path}_{size_name}.{ext}"
            self.disk.put(size_path, buffer.read())
            uploaded_paths[size_name] = size_path

        return uploaded_paths
