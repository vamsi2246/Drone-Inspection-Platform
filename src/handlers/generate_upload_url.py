"""
Generate S3 Pre-signed Upload URL Handler.
POST /inspections/{inspectionId}/upload-url
"""
import json
from typing import Any, Dict
from src.utils.decorators import lambda_handler_decorator
from src.schemas.validators import UploadUrlRequest, is_valid_id
from src.services.storage_service import StorageService
from src.utils.response import success_response
from src.exceptions.bad_request import BadRequestException

@lambda_handler_decorator
def handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Generates a pre-signed S3 upload URL.
    """
    path_parameters = event.get("pathParameters") or {}
    inspection_id = path_parameters.get("inspectionId")

    # Validate path parameter
    if not inspection_id or not is_valid_id(inspection_id, "INS-"):
        raise BadRequestException("Invalid or missing inspectionId path parameter")

    # Parse body
    body_str = event.get("body")
    body_dict = {}
    if body_str:
        try:
            body_dict = json.loads(body_str)
        except json.JSONDecodeError:
            raise BadRequestException("Invalid JSON format in request body")
            
    # Validate payload
    request_data = UploadUrlRequest(**body_dict)

    # Call storage service
    storage_service = StorageService()
    result = storage_service.generate_upload_url(
        inspection_id=inspection_id,
        content_type=request_data.content_type,
        file_name=request_data.file_name
    )

    return success_response(
        body=result,
        status_code=200,
        message="Pre-signed upload URL generated successfully"
    )
