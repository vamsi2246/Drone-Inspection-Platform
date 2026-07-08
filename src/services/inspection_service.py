"""
Inspection Service.
"""
from typing import Optional, Dict, Any, List
from src.exceptions.not_found import NotFoundException
from src.models.inspection import Inspection
from src.repositories.warehouse_repository import WarehouseRepository
from src.repositories.drone_repository import DroneRepository
from src.repositories.inspection_repository import InspectionRepository
from src.utils.helpers import generate_uuid, generate_iso_timestamp, serialize_pagination_token, deserialize_pagination_token
from src.utils.constants import PREFIX_INSPECTION, STATUS_CREATED
from src.config import settings

class InspectionService:
    def __init__(
        self,
        inspection_repo: Optional[InspectionRepository] = None,
        warehouse_repo: Optional[WarehouseRepository] = None,
        drone_repo: Optional[DroneRepository] = None
    ) -> None:
        self.inspection_repo = inspection_repo or InspectionRepository()
        self.warehouse_repo = warehouse_repo or WarehouseRepository()
        self.drone_repo = drone_repo or DroneRepository()

    def create_inspection(
        self,
        warehouse_id: str,
        drone_id: str,
        title: str,
        description: str
    ) -> Dict[str, Any]:
        """
        Creates a new drone inspection after verifying existence of warehouse and drone.
        """
        # Validate warehouse existence
        if not self.warehouse_repo.exists(warehouse_id):
            raise NotFoundException(f"Warehouse with ID '{warehouse_id}' not found.")

        # Validate drone existence
        if not self.drone_repo.exists(warehouse_id, drone_id):
            raise NotFoundException(f"Drone with ID '{drone_id}' not found in warehouse '{warehouse_id}'.")

        # Generate inspection
        inspection_id = generate_uuid(PREFIX_INSPECTION)
        timestamp = generate_iso_timestamp()

        inspection = Inspection(
            inspectionId=inspection_id,
            warehouseId=warehouse_id,
            droneId=drone_id,
            title=title,
            description=description,
            status=STATUS_CREATED,
            createdAt=timestamp,
            updatedAt=timestamp
        )

        self.inspection_repo.create_inspection(inspection)

        return {
            "inspectionId": inspection_id,
            "status": STATUS_CREATED
        }

    def list_inspections_by_warehouse(
        self,
        warehouse_id: str,
        limit: Optional[int] = None,
        next_token: Optional[str] = None,
        sort_order: str = "asc",
        status: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        List all inspections for a warehouse.
        """
        # Verify warehouse exists first to return HTTP 404 if not found
        if not self.warehouse_repo.exists(warehouse_id):
            raise NotFoundException(f"Warehouse with ID '{warehouse_id}' not found.")

        query_limit = limit or settings.default_page_size
        if query_limit > settings.max_page_size:
            query_limit = settings.max_page_size

        exclusive_start_key = deserialize_pagination_token(next_token)

        inspections, last_key = self.inspection_repo.list_by_warehouse(
            warehouse_id=warehouse_id,
            limit=query_limit,
            exclusive_start_key=exclusive_start_key,
            sort_order=sort_order,
            status=status
        )

        serialized_token = serialize_pagination_token(last_key)

        return {
            "inspections": [insp.model_dump(by_alias=True) for insp in inspections],
            "nextToken": serialized_token
        }

    def list_inspections_by_drone(
        self,
        drone_id: str,
        limit: Optional[int] = None,
        next_token: Optional[str] = None,
        sort_order: str = "asc",
        status: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        List all inspections performed by a drone.
        """
        query_limit = limit or settings.default_page_size
        if query_limit > settings.max_page_size:
            query_limit = settings.max_page_size

        exclusive_start_key = deserialize_pagination_token(next_token)

        inspections, last_key = self.inspection_repo.list_by_drone(
            drone_id=drone_id,
            limit=query_limit,
            exclusive_start_key=exclusive_start_key,
            sort_order=sort_order,
            status=status
        )

        serialized_token = serialize_pagination_token(last_key)

        return {
            "inspections": [insp.model_dump(by_alias=True) for insp in inspections],
            "nextToken": serialized_token
        }
