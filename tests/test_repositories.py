"""
Unit tests for the repository layer using mock DynamoDB.
"""
from typing import Any
import pytest
from src.repositories.warehouse_repository import WarehouseRepository
from src.repositories.drone_repository import DroneRepository
from src.repositories.inspection_repository import InspectionRepository
from src.repositories.image_repository import ImageRepository
from src.models.warehouse import Warehouse
from src.models.drone import Drone
from src.models.inspection import Inspection
from src.models.image import Image

def test_warehouse_repository(mock_dynamodb: Any) -> None:
    repo = WarehouseRepository(table=mock_dynamodb)
    warehouse = Warehouse(
        warehouseId="WH-1",
        name="Main Distribution",
        location="Austin, TX",
        createdAt="2025-01-01T00:00:00Z",
        updatedAt="2025-01-01T00:00:00Z"
    )
    
    # Save
    repo.create_warehouse(warehouse)
    
    # Get & Verify
    retrieved = repo.get_warehouse("WH-1")
    assert retrieved is not None
    assert retrieved.name == "Main Distribution"
    assert retrieved.location == "Austin, TX"

    # Exists
    assert repo.exists("WH-1") is True
    assert repo.exists("WH-non-existent") is False

def test_drone_repository(mock_dynamodb: Any) -> None:
    repo = DroneRepository(table=mock_dynamodb)
    drone = Drone(
        droneId="DRN-1",
        warehouseId="WH-1",
        model="DJI Mavic 3",
        serialNumber="SN-999-123",
        status="active",
        createdAt="2025-01-01T00:00:00Z",
        updatedAt="2025-01-01T00:00:00Z"
    )
    
    # Save
    repo.create_drone(drone)
    
    # Get & Verify
    retrieved = repo.get_drone("WH-1", "DRN-1")
    assert retrieved is not None
    assert retrieved.model == "DJI Mavic 3"
    assert retrieved.status == "active"

    # Exists
    assert repo.exists("WH-1", "DRN-1") is True
    assert repo.exists("WH-1", "DRN-non-existent") is False

def test_inspection_repository(mock_dynamodb: Any) -> None:
    repo = InspectionRepository(table=mock_dynamodb)
    inspection1 = Inspection(
        inspectionId="INS-1",
        warehouseId="WH-1",
        droneId="DRN-1",
        title="Roof A",
        description="Sector A checks",
        status="created",
        createdAt="2025-01-01T00:00:00Z",
        updatedAt="2025-01-01T00:00:00Z"
    )
    inspection2 = Inspection(
        inspectionId="INS-2",
        warehouseId="WH-1",
        droneId="DRN-1",
        title="Roof B",
        description="Sector B checks",
        status="in_progress",
        createdAt="2025-01-02T00:00:00Z",
        updatedAt="2025-01-02T00:00:00Z"
    )

    # Save
    repo.create_inspection(inspection1)
    repo.create_inspection(inspection2)

    # Get by ID only (lookup item)
    retrieved_lookup = repo.get_inspection_by_id_only("INS-1")
    assert retrieved_lookup is not None
    assert retrieved_lookup.title == "Roof A"

    # Get by composite keys
    retrieved_comp = repo.get_inspection_by_id("WH-1", "INS-2")
    assert retrieved_comp is not None
    assert retrieved_comp.title == "Roof B"

    # List by warehouse
    results, token = repo.list_by_warehouse("WH-1", limit=10)
    assert len(results) == 2
    assert token is None

    # List by warehouse with status filter
    results_filter, _ = repo.list_by_warehouse("WH-1", limit=10, status="in_progress")
    assert len(results_filter) == 1
    assert results_filter[0].inspection_id == "INS-2"

    # List by drone (using GSI1)
    results_drone, _ = repo.list_by_drone("DRN-1", limit=10)
    assert len(results_drone) == 2

def test_image_repository(mock_dynamodb: Any) -> None:
    repo = ImageRepository(table=mock_dynamodb)
    image = Image(
        imageId="IMG-1",
        inspectionId="INS-1",
        bucket="test-bucket",
        key="images/INS-1/IMG-1.jpg",
        contentType="image/jpeg",
        createdAt="2025-01-01T00:00:00Z"
    )

    # Save
    repo.create_image(image)

    # List by inspection
    results, token = repo.list_by_inspection("INS-1", limit=5)
    assert len(results) == 1
    assert results[0].image_id == "IMG-1"
    assert results[0].key == "images/INS-1/IMG-1.jpg"
