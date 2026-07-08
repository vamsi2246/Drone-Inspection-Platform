"""
HTTP Response Builder for API Gateway Proxy integration.
Enforces CORS headers and standardized payload structures.
"""
import json
from typing import Any, Dict, Optional
from src.config import settings

def build_response(
    status_code: int,
    success: bool,
    body: Optional[Any] = None,
    message: Optional[str] = None,
    error: Optional[str] = None,
    headers: Optional[Dict[str, str]] = None
) -> Dict[str, Any]:
    """
    Constructs a valid API Gateway Proxy response.
    """
    response_headers = {
        "Content-Type": "application/json",
        "Access-Control-Allow-Origin": settings.cors_allowed_origins,
        "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token",
        "Access-Control-Allow-Methods": "GET,POST,PUT,DELETE,OPTIONS",
    }
    if headers:
        response_headers.update(headers)

    payload: Dict[str, Any] = {"success": success}

    if success:
        if body is not None:
            # If body is already a dict with success, just merge or set, else set data
            if isinstance(body, dict) and "data" in body:
                payload.update(body)
            else:
                payload["data"] = body
        if message:
            payload["message"] = message
    else:
        payload["message"] = message or "An error occurred"
        payload["error"] = error or "INTERNAL_SERVER_ERROR"
        if body is not None:
            payload["details"] = body

    return {
        "statusCode": status_code,
        "headers": response_headers,
        "body": json.dumps(payload),
    }

def success_response(body: Any, status_code: int = 200, message: Optional[str] = None) -> Dict[str, Any]:
    return build_response(status_code=status_code, success=True, body=body, message=message)

def error_response(status_code: int, message: str, error: str, details: Optional[Any] = None) -> Dict[str, Any]:
    return build_response(status_code=status_code, success=False, message=message, error=error, body=details)
