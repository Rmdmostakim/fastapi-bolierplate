from fastapi import UploadFile, Form, HTTPException, status
from pydantic import EmailStr, constr
from typing import Optional
from core.storage import Storage

class ExampleController:

    @staticmethod
    async def upload(
        username: constr(min_length=3, max_length=50) = Form(...),
        email: EmailStr = Form(...),
        profile_picture: Optional[UploadFile] = None  # File can also be handled via Form(...)
    ):
        file_url = None

        # Store file if provided
        if profile_picture:
            if profile_picture.content_type not in ["image/jpeg", "image/png"]:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Only JPEG or PNG images are allowed"
                )
            
            # Generate a unique file path, e.g., "avatars/username_filename.ext"
            file_path = f"avatars/{username}_{profile_picture.filename}"

            # Store file using Storage facade
            Storage.store(profile_picture.file, file_path)

            # Get public URL
            file_url = Storage.url(file_path)

        return {
            "message": "User uploaded successfully!",
            "username": username,
            "email": email,
            "profile_picture_url": file_url
        }
