"""
Not Found Exception (HTTP 404).
"""
from src.exceptions.base import AppException

class NotFoundException(AppException):
    status_code: int = 404
    error_code: str = "NOT_FOUND"
