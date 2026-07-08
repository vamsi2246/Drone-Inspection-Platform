"""
List Inspections by Warehouse Handler.
GET /warehouses/{warehouseId}/inspections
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
    List all inspections belonging to a warehouse.
    """
    path_parameters = event.get("pathParameters") or {}
    warehouse_id = path_parameters.get("warehouseId")

    # Validate path parameter
    if not warehouse_id or not is_valid_id(warehouse_id, "WH-"):
        raise BadRequestException("Invalid or missing warehouseId path parameter")

    # Parse and validate query parameters
    query_params = event.get("queryStringParameters") or {}
    validated_params = QueryParamsRequest(**query_params)

    # Call inspection service
    inspection_service = InspectionService()
    result = inspection_service.list_inspections_by_warehouse(
        warehouse_id=warehouse_id,
        limit=validated_params.limit,
        next_token=validated_params.next_token,
        sort_order=validated_params.sort_order or "asc",
        status=validated_params.status
    )

    return success_response(
        body=result,
        status_code=200,
        message="Warehouse inspections retrieved successfully"
    )
