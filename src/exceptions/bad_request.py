"""
Bad Request Exception (HTTP 400 or HTTP 422).
"""
from typing import Optional, Any
from src.exceptions.base import AppException

class BadRequestException(AppException):
    status_code: int = 400
    error_code: str = "BAD_REQUEST"

class ValidationException(AppException):
    status_code: int = 422
    error_code: str = "VALIDATION_ERROR"
