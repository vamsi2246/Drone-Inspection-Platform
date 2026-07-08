"""
Create Inspection Handler.
POST /inspections
"""
import json
from typing import Any, Dict
from src.utils.decorators import lambda_handler_decorator
from src.schemas.validators import CreateInspectionRequest
from src.services.inspection_service import InspectionService
from src.utils.response import success_response
from src.exceptions.bad_request import BadRequestException

@lambda_handler_decorator
def handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Creates an inspection.
    """
    body_str = event.get("body")
    if not body_str:
        raise BadRequestException("Missing request body")
    
    try:
        body_dict = json.loads(body_str)
    except json.JSONDecodeError:
        raise BadRequestException("Invalid JSON format in request body")
        
    # Validate request payload via Pydantic
    request_data = CreateInspectionRequest(**body_dict)

    # Call inspection service
    inspection_service = InspectionService()
    result = inspection_service.create_inspection(
        warehouse_id=request_data.warehouse_id,
        drone_id=request_data.drone_id,
        title=request_data.title,
        description=request_data.description
    )

    return success_response(
        body=result,
        status_code=201,
        message="Inspection created successfully"
    )
