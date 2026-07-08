"""
Unit tests for request validators and Pydantic schemas.
"""
import pytest
from pydantic import ValidationError
from src.schemas.validators import CreateInspectionRequest, UploadUrlRequest, QueryParamsRequest, is_valid_id

def test_id_validation_helper() -> None:
    # Valid warehouse prefix and UUID
    assert is_valid_id("WH-12345678-1234-5678-1234-567812345678", "WH-") is True
    # Invalid UUID suffix
    assert is_valid_id("WH-invalid-uuid-suffix", "WH-") is False
    # Valid standard UUID without prefix
    assert is_valid_id("12345678-1234-5678-1234-567812345678", "WH-") is True
    # Valid alphanumeric ID (like warehouse-1)
    assert is_valid_id("warehouse-1", "WH-") is True
    # Invalid characters
    assert is_valid_id("warehouse#1", "WH-") is False
    # Empty
    assert is_valid_id("", "WH-") is False

def test_create_inspection_request_valid() -> None:
    payload = {
        "warehouseId": "WH-12345678-1234-5678-1234-567812345678",
        "droneId": "DRN-12345678-1234-5678-1234-567812345678",
        "title": "Roof damage inspection",
        "description": "Inspecting cracks on north roof sector"
    }
    req = CreateInspectionRequest(**payload)
    assert req.warehouse_id == payload["warehouseId"]
    assert req.drone_id == payload["droneId"]
    assert req.title == "Roof damage inspection"
    assert req.description == "Inspecting cracks on north roof sector"

def test_create_inspection_request_invalid_ids() -> None:
    payload = {
        "warehouseId": "invalid_id#",
        "droneId": "DRN-12345678-1234-5678-1234-567812345678",
        "title": "Roof damage inspection",
        "description": "Inspecting cracks on north roof sector"
    }
    with pytest.raises(ValidationError) as exc_info:
        CreateInspectionRequest(**payload)
    assert "warehouseId" in str(exc_info.value)

def test_create_inspection_request_empty_title() -> None:
    payload = {
        "warehouseId": "warehouse-1",
        "droneId": "drone-3",
        "title": "   ",
        "description": "Valid description"
    }
    with pytest.raises(ValidationError) as exc_info:
        CreateInspectionRequest(**payload)
    assert "title" in str(exc_info.value)

def test_create_inspection_request_oversized_fields() -> None:
    payload = {
        "warehouseId": "warehouse-1",
        "droneId": "drone-3",
        "title": "A" * 201, # Max is 200
        "description": "Valid description"
    }
    with pytest.raises(ValidationError) as exc_info:
        CreateInspectionRequest(**payload)
    assert "title" in str(exc_info.value)

def test_upload_url_request_valid() -> None:
    req = UploadUrlRequest(contentType="image/png", fileName="test.png")
    assert req.content_type == "image/png"
    assert req.file_name == "test.png"

def test_upload_url_request_invalid_mimetype() -> None:
    with pytest.raises(ValidationError):
        UploadUrlRequest(contentType="application/pdf")

def test_query_params_request_valid() -> None:
    params = {
        "limit": "10",
        "sortOrder": "desc",
        "status": "created"
    }
    req = QueryParamsRequest(**params)
    assert req.limit == 10
    assert req.sort_order == "desc"
    assert req.status == "created"

def test_query_params_request_invalid_sort() -> None:
    with pytest.raises(ValidationError):
        QueryParamsRequest(sortOrder="random")

def test_query_params_request_invalid_status() -> None:
    with pytest.raises(ValidationError):
        QueryParamsRequest(status="unknown")
