import os
import uuid

import cloudinary
import cloudinary.uploader
from dotenv import load_dotenv
from fastapi import HTTPException, status

load_dotenv()

cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),
    secure=True,
)

ALLOWED_MIME_TYPES = {
    "application/pdf",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "image/jpeg",
    "image/png",
    "image/webp",
}

MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB


def upload_document(file_bytes: bytes, filename: str, content_type: str) -> str:
    """
    Upload a document to Cloudinary and return its secure URL.

    Args:
        file_bytes: Raw file content
        filename: Original filename
        content_type: MIME type of the file

    Returns:
        Secure URL of the uploaded document
    """
    if content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type: {content_type}. Allowed: PDF, DOC, DOCX, JPEG, PNG, WEBP.",
        )

    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File size exceeds the 10 MB limit.",
        )

    # Use a UUID suffix to avoid name collisions
    name, ext = os.path.splitext(os.path.basename(filename))
    public_id = f"{name}_{uuid.uuid4().hex}{ext}"

    try:
        result = cloudinary.uploader.upload(
            file_bytes,
            public_id=public_id,
            resource_type="auto",
            overwrite=False,
        )
        return result["secure_url"]
    except Exception as e:
        print(f"[Cloudinary Upload Error] {type(e).__name__}: {e}")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Cloudinary upload failed: {str(e)}",
        )
