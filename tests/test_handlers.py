"""
Unit tests for Lambda handlers using API Gateway proxy events.
"""
import json
from typing import Any
from src.handlers.health_check import handler as health_handler
from src.handlers.swagger import handler as swagger_handler
from src.handlers.create_inspection import handler as create_inspection_handler
from src.handlers.list_inspections_by_warehouse import handler as list_warehouse_handler
from src.handlers.list_inspections_by_drone import handler as list_drone_handler
from src.handlers.generate_upload_url import handler as upload_url_handler
from src.handlers.list_images import handler as list_images_handler

from src.repositories.warehouse_repository import WarehouseRepository
from src.repositories.drone_repository import DroneRepository
from src.repositories.inspection_repository import InspectionRepository
from src.models.warehouse import Warehouse
from src.models.drone import Drone
from src.models.inspection import Inspection

def test_health_check_handler(mock_dynamodb: Any, mock_context: Any) -> None:
    event = {
        "httpMethod": "GET",
        "path": "/health"
    }
    response = health_handler(event, mock_context)
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["success"] is True
    assert body["data"]["status"] == "healthy"

def test_swagger_spec_handler(mock_context: Any) -> None:
    event = {
        "httpMethod": "GET",
        "path": "/swagger"
    }
    response = swagger_handler(event, mock_context)
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["success"] is True
    assert "paths" in body["data"]

def test_create_inspection_handler_success(mock_dynamodb: Any, mock_context: Any) -> None:
    # Seed warehouse and drone
    WarehouseRepository(table=mock_dynamodb).create_warehouse(Warehouse(
        warehouseId="warehouse-123",
        name="Austin Warehouse",
        location="Austin, TX",
        createdAt="2025-01-01T00:00:00Z",
        updatedAt="2025-01-01T00:00:00Z"
    ))
    DroneRepository(table=mock_dynamodb).create_drone(Drone(
        droneId="drone-456",
        warehouseId="warehouse-123",
        model="Mavic 3 Pro",
        serialNumber="SN-001",
        status="active",
        createdAt="2025-01-01T00:00:00Z",
        updatedAt="2025-01-01T00:00:00Z"
    ))

    event = {
        "httpMethod": "POST",
        "path": "/inspections",
        "body": json.dumps({
            "warehouseId": "warehouse-123",
            "droneId": "drone-456",
            "title": "Roof damage inspection",
            "description": "Inspecting north sector roof panel"
        })
    }
    
    response = create_inspection_handler(event, mock_context)
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert body["success"] is True
    assert "inspectionId" in body["data"]

def test_create_inspection_handler_validation_error(mock_dynamodb: Any, mock_context: Any) -> None:
    event = {
        "httpMethod": "POST",
        "path": "/inspections",
        "body": json.dumps({
            "warehouseId": "", # Invalid empty
            "droneId": "drone-456",
            "title": "Inspection",
            "description": "Desc"
        })
    }
    response = create_inspection_handler(event, mock_context)
    assert response["statusCode"] == 422
    body = json.loads(response["body"])
    assert body["success"] is False
    assert body["error"] == "VALIDATION_ERROR"

def test_list_warehouse_inspections_handler(mock_dynamodb: Any, mock_context: Any) -> None:
    # Seed warehouse
    WarehouseRepository(table=mock_dynamodb).create_warehouse(Warehouse(
        warehouseId="warehouse-123",
        name="Austin Warehouse",
        location="Austin, TX",
        createdAt="2025-01-01T00:00:00Z",
        updatedAt="2025-01-01T00:00:00Z"
    ))

    event = {
        "httpMethod": "GET",
        "path": "/warehouses/warehouse-123/inspections",
        "pathParameters": {
            "warehouseId": "warehouse-123"
        },
        "queryStringParameters": {
            "limit": "5",
            "sortOrder": "asc"
        }
    }
    response = list_warehouse_handler(event, mock_context)
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["success"] is True
    assert "inspections" in body["data"]

def test_list_drone_inspections_handler(mock_dynamodb: Any, mock_context: Any) -> None:
    event = {
        "httpMethod": "GET",
        "path": "/drones/drone-123/inspections",
        "pathParameters": {
            "droneId": "drone-123"
        },
        "queryStringParameters": {
            "limit": "5"
        }
    }
    response = list_drone_handler(event, mock_context)
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["success"] is True

def test_generate_upload_url_handler(mock_dynamodb: Any, mock_s3: Any, mock_context: Any) -> None:
    # Seed inspection lookup item
    InspectionRepository(table=mock_dynamodb).create_inspection(Inspection(
        inspectionId="INS-11111111-2222-3333-4444-555555555555",
        warehouseId="WH-1",
        droneId="DRN-1",
        title="Inspection A",
        description="Desc A",
        status="created",
        createdAt="2025-01-01T00:00:00Z",
        updatedAt="2025-01-01T00:00:00Z"
    ))

    event = {
        "httpMethod": "POST",
        "path": "/inspections/INS-11111111-2222-3333-4444-555555555555/upload-url",
        "pathParameters": {
            "inspectionId": "INS-11111111-2222-3333-4444-555555555555"
        },
        "body": json.dumps({
            "contentType": "image/jpeg",
            "fileName": "test.jpg"
        })
    }
    response = upload_url_handler(event, mock_context)
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["success"] is True
    assert "uploadUrl" in body["data"]

def test_list_images_handler(mock_dynamodb: Any, mock_context: Any) -> None:
    # Seed inspection lookup item
    InspectionRepository(table=mock_dynamodb).create_inspection(Inspection(
        inspectionId="inspection-123",
        warehouseId="warehouse-1",
        droneId="drone-1",
        title="Inspection A",
        description="Desc A",
        status="created",
        createdAt="2025-01-01T00:00:00Z",
        updatedAt="2025-01-01T00:00:00Z"
    ))

    event = {
        "httpMethod": "GET",
        "path": "/inspections/inspection-123/images",
        "pathParameters": {
            "inspectionId": "inspection-123"
        }
    }
    response = list_images_handler(event, mock_context)
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["success"] is True
    assert "images" in body["data"]
