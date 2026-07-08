"""
Conflict Exception (HTTP 409).
"""
from src.exceptions.base import AppException

class ConflictException(AppException):
    status_code: int = 409
    error_code: str = "CONFLICT"
