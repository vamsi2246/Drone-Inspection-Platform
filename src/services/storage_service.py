"""
Storage Service for S3 image pre-signed upload URL generation and metadata management.
"""
import mimetypes
from typing import Optional, Dict, Any
import boto3
from botocore.config import Config
from src.exceptions.not_found import NotFoundException
from src.models.image import Image
from src.repositories.image_repository import ImageRepository
from src.repositories.inspection_repository import InspectionRepository
from src.utils.helpers import generate_uuid, generate_iso_timestamp, serialize_pagination_token, deserialize_pagination_token
from src.utils.constants import PREFIX_IMAGE, S3_KEY_PREFIX
from src.config import settings

class StorageService:
    def __init__(
        self,
        image_repo: Optional[ImageRepository] = None,
        inspection_repo: Optional[InspectionRepository] = None,
        s3_client: Optional[Any] = None
    ) -> None:
        self.image_repo = image_repo or ImageRepository()
        self.inspection_repo = inspection_repo or InspectionRepository()
        if s3_client is not None:
            self.s3_client = s3_client
        else:
            # Configure signature version v4 for pre-signed URLs
            s3_config = Config(signature_version="s3v4")
            self.s3_client = boto3.client("s3", region_name=settings.aws_region, config=s3_config)

    def generate_upload_url(
        self,
        inspection_id: str,
        content_type: str = "image/jpeg",
        file_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generates an S3 pre-signed upload URL for inspection image and stores metadata in DynamoDB.
        """
        # Validate that the inspection exists
        inspection = self.inspection_repo.get_inspection_by_id_only(inspection_id)
        if not inspection:
            raise NotFoundException(f"Inspection with ID '{inspection_id}' not found.")

        # Generate unique image ID and determine file extension
        image_id = generate_uuid(PREFIX_IMAGE)
        ext = mimetypes.guess_extension(content_type) or ".jpg"
        # Guess extension might return .jpe, normalize it
        if ext == ".jpe":
            ext = ".jpg"
            
        target_file_name = file_name or f"{image_id}{ext}"
        s3_key = f"{S3_KEY_PREFIX}{inspection_id}/{image_id}{ext}"

        # Generate pre-signed PUT URL
        try:
            upload_url = self.s3_client.generate_presigned_url(
                ClientMethod="put_object",
                Params={
                    "Bucket": settings.s3_bucket_name,
                    "Key": s3_key,
                    "ContentType": content_type
                },
                ExpiresIn=settings.s3_presigned_url_expiry
            )
        except Exception as e:
            raise RuntimeError(f"Failed to generate S3 pre-signed URL: {str(e)}")

        # Create Image Metadata in DynamoDB
        timestamp = generate_iso_timestamp()
        image_metadata = Image(
            imageId=image_id,
            inspectionId=inspection_id,
            bucket=settings.s3_bucket_name,
            key=s3_key,
            contentType=content_type,
            createdAt=timestamp
        )
        self.image_repo.create_image(image_metadata)

        return {
            "uploadUrl": upload_url,
            "key": s3_key,
            "imageId": image_id
        }

    def list_images(
        self,
        inspection_id: str,
        limit: Optional[int] = None,
        next_token: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        List all image metadata for a given inspection.
        """
        # Verify inspection exists
        inspection = self.inspection_repo.get_inspection_by_id_only(inspection_id)
        if not inspection:
            raise NotFoundException(f"Inspection with ID '{inspection_id}' not found.")

        query_limit = limit or settings.default_page_size
        if query_limit > settings.max_page_size:
            query_limit = settings.max_page_size

        exclusive_start_key = deserialize_pagination_token(next_token)

        images, last_key = self.image_repo.list_by_inspection(
            inspection_id=inspection_id,
            limit=query_limit,
            exclusive_start_key=exclusive_start_key
        )

        serialized_token = serialize_pagination_token(last_key)

        return {
            "images": [img.model_dump(by_alias=True) for img in images],
            "nextToken": serialized_token
        }
