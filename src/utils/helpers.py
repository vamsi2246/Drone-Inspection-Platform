"""
Common helper functions for timestamps, UUIDs, and pagination token serialization.
"""
import base64
import json
import uuid
from datetime import datetime, timezone
from typing import Optional, Dict, Any

def generate_uuid(prefix: str = "") -> str:
    """
    Generates a unique identifier with a given prefix.
    Example: generate_uuid("INS-") -> "INS-d09618c7-43fb-464a-9ef8-e047535b7194"
    """
    clean_uuid = str(uuid.uuid4())
    return f"{prefix}{clean_uuid}"

def generate_iso_timestamp() -> str:
    """
    Generates current ISO8601 timestamp in UTC.
    """
    return datetime.now(timezone.utc).isoformat()

def serialize_pagination_token(last_evaluated_key: Optional[Dict[str, Any]]) -> Optional[str]:
    """
    Converts DynamoDB LastEvaluatedKey dictionary into a base64 encoded string.
    """
    if not last_evaluated_key:
        return None
    try:
        json_str = json.dumps(last_evaluated_key)
        return base64.b64encode(json_str.encode("utf-8")).decode("utf-8")
    except Exception:
        return None

def deserialize_pagination_token(token: Optional[str]) -> Optional[Dict[str, Any]]:
    """
    Converts a base64 encoded string back to a DynamoDB ExclusiveStartKey dictionary.
    """
    if not token:
        return None
    try:
        decoded_bytes = base64.b64decode(token.encode("utf-8"))
        return json.loads(decoded_bytes.decode("utf-8"))
    except Exception:
        return None
