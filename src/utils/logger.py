"""
Structured JSON logger for CloudWatch.
"""
import json
import logging
import sys
from typing import Any, Dict
from src.config import settings

class JSONFormatter(logging.Formatter):
    """
    Custom formatter that outputs log records in structured JSON format.
    """
    def format(self, record: logging.LogRecord) -> str:
        log_data: Dict[str, Any] = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "message": record.getMessage(),
            "logger": record.name,
        }

        # Include request metadata if injected (e.g. from handler decorators)
        if hasattr(record, "request_id"):
            log_data["request_id"] = getattr(record, "request_id")
        if hasattr(record, "function_name"):
            log_data["function_name"] = getattr(record, "function_name")
        if hasattr(record, "execution_time_ms"):
            log_data["execution_time_ms"] = getattr(record, "execution_time_ms")

        # Capture exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        # Merge standard extra properties if they exist
        if hasattr(record, "extra_info") and isinstance(record.extra_info, dict): # type: ignore
            log_data.update(record.extra_info) # type: ignore

        return json.dumps(log_data)

def get_logger(name: str) -> logging.Logger:
    """
    Returns a configured Logger with JSON Formatter.
    """
    logger = logging.getLogger(name)
    # Remove existing handlers to avoid duplicates
    if logger.hasHandlers():
        logger.handlers.clear()
        
    handler = logging.StreamHandler(sys.stdout)
    formatter = JSONFormatter()
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(settings.log_level)
    logger.propagate = False
    return logger
