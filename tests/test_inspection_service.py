"""
Unit tests for the InspectionService layer.
"""
from typing import Any
import pytest
from src.services.inspection_service import InspectionService
from src.repositories.warehouse_repository import WarehouseRepository
from src.repositories.drone_repository import DroneRepository
from src.repositories.inspection_repository import InspectionRepository
from src.models.warehouse import Warehouse
from src.models.drone import Drone
from src.exceptions.not_found import NotFoundException

@pytest.fixture
def setup_service(mock_dynamodb: Any) -> tuple[InspectionService, WarehouseRepository, DroneRepository, InspectionRepository]:
    w_repo = WarehouseRepository(table=mock_dynamodb)
    d_repo = DroneRepository(table=mock_dynamodb)
    i_repo = InspectionRepository(table=mock_dynamodb)
    service = InspectionService(inspection_repo=i_repo, warehouse_repo=w_repo, drone_repo=d_repo)
    return service, w_repo, d_repo, i_repo

def test_create_inspection_success(setup_service: tuple) -> None:
    service, w_repo, d_repo, _ = setup_service

    # Seed warehouse and drone
    w_repo.create_warehouse(Warehouse(
        warehouseId="WH-123",
        name="Austin Warehouse",
        location="Austin, TX",
        createdAt="2025-01-01T00:00:00Z",
        updatedAt="2025-01-01T00:00:00Z"
    ))
    d_repo.create_drone(Drone(
        droneId="DRN-456",
        warehouseId="WH-123",
        model="Mavic 3 Pro",
        serialNumber="SN-001",
        status="active",
        createdAt="2025-01-01T00:00:00Z",
        updatedAt="2025-01-01T00:00:00Z"
    ))

    result = service.create_inspection(
        warehouse_id="WH-123",
        drone_id="DRN-456",
        title="Roof Damage Inspection",
        description="Scanning south roof panel"
    )

    assert "inspectionId" in result
    assert result["status"] == "created"

def test_create_inspection_warehouse_not_found(setup_service: tuple) -> None:
    service, _, _, _ = setup_service
    
    with pytest.raises(NotFoundException) as exc_info:
        service.create_inspection(
            warehouse_id="WH-non-existent",
            drone_id="DRN-456",
            title="Inspection",
            description="Inspection desc"
        )
    assert "Warehouse" in str(exc_info.value)

def test_create_inspection_drone_not_found(setup_service: tuple) -> None:
    service, w_repo, _, _ = setup_service
    
    # Seed warehouse only
    w_repo.create_warehouse(Warehouse(
        warehouseId="WH-123",
        name="Austin Warehouse",
        location="Austin, TX",
        createdAt="2025-01-01T00:00:00Z",
        updatedAt="2025-01-01T00:00:00Z"
    ))
    
    with pytest.raises(NotFoundException) as exc_info:
        service.create_inspection(
            warehouse_id="WH-123",
            drone_id="DRN-non-existent",
            title="Inspection",
            description="Inspection desc"
        )
    assert "Drone" in str(exc_info.value)

def test_list_inspections_by_warehouse_success(setup_service: tuple) -> None:
    service, w_repo, d_repo, _ = setup_service

    # Seed warehouse and drone
    w_repo.create_warehouse(Warehouse(
        warehouseId="WH-123",
        name="Austin Warehouse",
        location="Austin, TX",
        createdAt="2025-01-01T00:00:00Z",
        updatedAt="2025-01-01T00:00:00Z"
    ))
    d_repo.create_drone(Drone(
        droneId="DRN-456",
        warehouseId="WH-123",
        model="Mavic 3 Pro",
        serialNumber="SN-001",
        status="active",
        createdAt="2025-01-01T00:00:00Z",
        updatedAt="2025-01-01T00:00:00Z"
    ))

    # Create two inspections
    service.create_inspection("WH-123", "DRN-456", "Inspection 1", "Desc 1")
    service.create_inspection("WH-123", "DRN-456", "Inspection 2", "Desc 2")

    result = service.list_inspections_by_warehouse("WH-123", limit=10)
    assert len(result["inspections"]) == 2
    assert result["nextToken"] is None

def test_list_inspections_by_warehouse_not_found(setup_service: tuple) -> None:
    service, _, _, _ = setup_service
    with pytest.raises(NotFoundException):
        service.list_inspections_by_warehouse("WH-non-existent")
