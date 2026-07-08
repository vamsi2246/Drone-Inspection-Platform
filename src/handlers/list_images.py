"""
List Images Metadata Handler.
GET /inspections/{inspectionId}/images
"""
from typing import Any, Dict
from src.utils.decorators import lambda_handler_decorator
from src.schemas.validators import QueryParamsRequest, is_valid_id
from src.services.storage_service import StorageService
from src.utils.response import success_response
from src.exceptions.bad_request import BadRequestException

@lambda_handler_decorator
def handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    List all uploaded image metadata for an inspection.
    """
    path_parameters = event.get("pathParameters") or {}
    inspection_id = path_parameters.get("inspectionId")

    # Validate path parameter
    if not inspection_id or not is_valid_id(inspection_id, "INS-"):
        raise BadRequestException("Invalid or missing inspectionId path parameter")

    # Parse and validate query parameters
    query_params = event.get("queryStringParameters") or {}
    validated_params = QueryParamsRequest(**query_params)

    # Call storage service
    storage_service = StorageService()
    result = storage_service.list_images(
        inspection_id=inspection_id,
        limit=validated_params.limit,
        next_token=validated_params.next_token
    )

    return success_response(
        body=result,
        status_code=200,
        message="Inspection images retrieved successfully"
    )
