"""
List Inspections by Drone Handler.
GET /drones/{droneId}/inspections
"""
from typing import Any, Dict
from src.utils.decorators import lambda_handler_decorator
from src.schemas.validators import QueryParamsRequest, is_valid_id
from src.services.inspection_service import InspectionService
from src.utils.response import success_response
from src.exceptions.bad_request import BadRequestException

@lambda_handler_decorator
def handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    List all inspections for a drone.
    """
    path_parameters = event.get("pathParameters") or {}
    drone_id = path_parameters.get("droneId")

    # Validate path parameter
    if not drone_id or not is_valid_id(drone_id, "DRN-"):
        raise BadRequestException("Invalid or missing droneId path parameter")

    # Parse and validate query parameters
    query_params = event.get("queryStringParameters") or {}
    validated_params = QueryParamsRequest(**query_params)

    # Call inspection service
    inspection_service = InspectionService()
    result = inspection_service.list_inspections_by_drone(
        drone_id=drone_id,
        limit=validated_params.limit,
        next_token=validated_params.next_token,
        sort_order=validated_params.sort_order or "asc",
        status=validated_params.status
    )

    return success_response(
        body=result,
        status_code=200,
        message="Drone inspections retrieved successfully"
    )
