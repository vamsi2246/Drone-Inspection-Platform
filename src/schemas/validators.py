"""
Pydantic schemas and validation logic for incoming requests.
"""
import re
from typing import Optional
from pydantic import BaseModel, Field, field_validator, ValidationInfo
from src.exceptions.bad_request import BadRequestException
from src.utils.constants import VALID_INSPECTION_STATUSES

# Regex for standard UUIDv4
UUID_REGEX = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")

def is_valid_id(value: str, prefix_hint: str) -> bool:
    """
    Validates if the ID is a non-empty string.
    If it is a valid UUID or starts with a valid prefix and suffix UUID, returns True.
    Otherwise, allows alphanumeric/hyphen/underscore identifiers (like warehouse-1, WH-123)
    but rejects empty strings and invalid characters.
    """
    if not value or not isinstance(value, str):
        return False
    value_stripped = value.strip()
    if not value_stripped:
        return False

    # Check if standard UUID
    if UUID_REGEX.match(value_stripped):
        return True

    # Check if prefixed UUID
    has_prefix = False
    for prefix in ["WH-", "DRN-", "INS-", "IMG-"]:
        if value_stripped.startswith(prefix):
            has_prefix = True
            uuid_part = value_stripped[len(prefix):]
            if UUID_REGEX.match(uuid_part):
                return True

    # If it has a prefix but didn't match UUID suffix, it's invalid
    if has_prefix:
        return False

    # Fallback: allow alphanumeric/hyphen/underscore (like warehouse-1)
    alphanumeric_regex = re.compile(r"^[a-zA-Z0-9\-_]+$")
    return bool(alphanumeric_regex.match(value_stripped))

class CreateInspectionRequest(BaseModel):
    warehouse_id: str = Field(..., alias="warehouseId")
    drone_id: str = Field(..., alias="droneId")
    title: str = Field(...)
    description: str = Field(...)

    @field_validator("warehouse_id")
    @classmethod
    def validate_warehouse_id(cls, v: str) -> str:
        if not is_valid_id(v, "WH-"):
            raise ValueError("Invalid warehouseId. Must be a valid UUID or alphanumeric identifier.")
        return v.strip()

    @field_validator("drone_id")
    @classmethod
    def validate_drone_id(cls, v: str) -> str:
        if not is_valid_id(v, "DRN-"):
            raise ValueError("Invalid droneId. Must be a valid UUID or alphanumeric identifier.")
        return v.strip()

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str) -> str:
        v_stripped = v.strip() if v else ""
        if not v_stripped:
            raise ValueError("title cannot be empty or null.")
        if len(v_stripped) > 200:
            raise ValueError("title is too long (maximum 200 characters).")
        return v_stripped

    @field_validator("description")
    @classmethod
    def validate_description(cls, v: str) -> str:
        v_stripped = v.strip() if v else ""
        if not v_stripped:
            raise ValueError("description cannot be empty or null.")
        if len(v_stripped) > 1000:
            raise ValueError("description is too long (maximum 1000 characters).")
        return v_stripped

class UploadUrlRequest(BaseModel):
    content_type: str = Field("image/jpeg", alias="contentType")
    file_name: Optional[str] = Field(None, alias="fileName")

    @field_validator("content_type")
    @classmethod
    def validate_content_type(cls, v: str) -> str:
        valid_types = {"image/jpeg", "image/png", "image/jpg", "image/webp"}
        if v.lower() not in valid_types:
            raise ValueError(f"Unsupported contentType. Allowed types: {', '.join(valid_types)}")
        return v.lower()

class QueryParamsRequest(BaseModel):
    limit: Optional[int] = Field(None)
    next_token: Optional[str] = Field(None, alias="nextToken")
    sort_order: Optional[str] = Field("asc", alias="sortOrder")
    status: Optional[str] = Field(None)

    @field_validator("sort_order")
    @classmethod
    def validate_sort_order(cls, v: Optional[str]) -> Optional[str]:
        if v:
            v_lower = v.lower()
            if v_lower not in {"asc", "desc"}:
                raise ValueError("sortOrder must be 'asc' or 'desc'")
            return v_lower
        return "asc"

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: Optional[str]) -> Optional[str]:
        if v:
            v_lower = v.lower()
            if v_lower not in VALID_INSPECTION_STATUSES:
                raise ValueError(f"status must be one of: {', '.join(VALID_INSPECTION_STATUSES)}")
            return v_lower
        return None
