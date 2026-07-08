"""
Base exception for the application.
"""
from typing import Optional, Any

class AppException(Exception):
    status_code: int = 500
    error_code: str = "INTERNAL_SERVER_ERROR"

    def __init__(self, message: str, details: Optional[Any] = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details

    def to_dict(self) -> dict:
        result = {
            "success": False,
            "message": self.message,
            "error": self.error_code
        }
        if self.details is not None:
            result["details"] = self.details
        return result
