"""
Logging and Error Handling decorators for AWS Lambda handlers.
"""
import time
import traceback
from functools import wraps
from typing import Any, Callable, Dict
from pydantic import ValidationError
from src.exceptions.base import AppException
from src.utils.logger import get_logger
from src.utils.response import error_response

logger = get_logger("LambdaHandlerDecorator")

def lambda_handler_decorator(func: Callable[[Dict[str, Any], Any], Dict[str, Any]]) -> Callable[[Dict[str, Any], Any], Dict[str, Any]]:
    """
    Decorator for Lambda handlers that performs:
    1. Structured JSON Logging of request and response.
    2. Execution time tracking.
    3. Centralized Exception Handling:
       - AppException (maps to subclass status code and error code).
       - Pydantic ValidationError (HTTP 422 with detailed field errors).
       - Generic Exceptions (HTTP 500 with sanitized messages).
    4. CORS compatibility (handled via response builder).
    """
    @wraps(func)
    def wrapper(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
        request_id = getattr(context, "aws_request_id", "local-request-id")
        function_name = getattr(context, "function_name", "local-function")
        
        # Logging incoming event basic info
        http_method = event.get("httpMethod", "UNKNOWN")
        path = event.get("path", "UNKNOWN")
        logger.info(
            f"Incoming request: {http_method} {path}",
            extra={"extra_info": {"request_id": request_id, "function_name": function_name, "http_method": http_method, "path": path}}
        )

        start_time = time.perf_counter()
        
        try:
            # Execute handler
            response = func(event, context)
            
            elapsed_time_ms = (time.perf_counter() - start_time) * 1000.0
            logger.info(
                f"Request processed successfully: {response.get('statusCode', 200)}",
                extra={"extra_info": {
                    "request_id": request_id,
                    "function_name": function_name,
                    "execution_time_ms": round(elapsed_time_ms, 2),
                    "http_method": http_method,
                    "path": path
                }}
            )
            return response
            
        except ValidationError as val_err:
            # Handle Pydantic Validation Error
            elapsed_time_ms = (time.perf_counter() - start_time) * 1000.0
            errors = []
            for err in val_err.errors():
                # Extract field and message
                field_path = ".".join(str(p) for p in err["loc"])
                errors.append({
                    "field": field_path,
                    "message": err["msg"],
                    "type": err["type"]
                })
            
            logger.warning(
                f"Request validation failed: {val_err}",
                extra={"extra_info": {
                    "request_id": request_id,
                    "function_name": function_name,
                    "execution_time_ms": round(elapsed_time_ms, 2),
                    "validation_errors": errors
                }}
            )
            return error_response(
                status_code=422,
                message="Validation failed",
                error="VALIDATION_ERROR",
                details=errors
            )
            
        except AppException as app_err:
            # Handle Custom App Exceptions
            elapsed_time_ms = (time.perf_counter() - start_time) * 1000.0
            logger.warning(
                f"Application error occurred [{app_err.error_code}]: {app_err.message}",
                extra={"extra_info": {
                    "request_id": request_id,
                    "function_name": function_name,
                    "execution_time_ms": round(elapsed_time_ms, 2),
                    "error_code": app_err.error_code,
                    "details": app_err.details
                }}
            )
            return error_response(
                status_code=app_err.status_code,
                message=app_err.message,
                error=app_err.error_code,
                details=app_err.details
            )
            
        except Exception as generic_err:
            # Handle Unhandled System Exceptions
            elapsed_time_ms = (time.perf_counter() - start_time) * 1000.0
            tb = "".join(traceback.format_exception(None, generic_err, generic_err.__traceback__))
            logger.error(
                f"Unhandled exception occurred: {generic_err}\n{tb}",
                extra={"extra_info": {
                    "request_id": request_id,
                    "function_name": function_name,
                    "execution_time_ms": round(elapsed_time_ms, 2)
                }}
            )
            return error_response(
                status_code=500,
                message="Internal server error occurred",
                error="INTERNAL_SERVER_ERROR",
                details={"traceback": tb} if settings.environment == "development" else None
            )

    return wrapper
