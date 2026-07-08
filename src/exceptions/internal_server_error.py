"""
Internal Server Error Exception (HTTP 500).
"""
from src.exceptions.base import AppException

class InternalServerErrorException(AppException):
    status_code: int = 500
    error_code: str = "INTERNAL_SERVER_ERROR"
