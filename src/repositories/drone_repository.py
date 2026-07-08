"""
Drone Repository.
"""
from typing import Optional, Dict, Any
import boto3
from src.config import settings
from src.models.drone import Drone
from src.utils.constants import PK_PREFIX_WAREHOUSE, SK_PREFIX_DRONE

class DroneRepository:
    def __init__(self, table: Optional[Any] = None) -> None:
        if table is not None:
            self.table = table
        else:
            db = boto3.resource("dynamodb", region_name=settings.aws_region)
            self.table = db.Table(settings.dynamodb_table_name)

    def get_drone(self, warehouse_id: str, drone_id: str) -> Optional[Drone]:
        """
        Retrieves a drone by warehouse ID and drone ID.
        """
        pk = f"{PK_PREFIX_WAREHOUSE}{warehouse_id}"
        sk = f"{SK_PREFIX_DRONE}{drone_id}"
        
        response = self.table.get_item(
            Key={
                "PK": pk,
                "SK": sk
            }
        )
        item = response.get("Item")
        if not item:
            return None
        return Drone.from_dynamo_item(item)

    def create_drone(self, drone: Drone) -> None:
        """
        Creates/saves a drone.
        """
        self.table.put_item(Item=drone.to_dynamo_item())

    def exists(self, warehouse_id: str, drone_id: str) -> bool:
        """
        Checks if a drone exists.
        """
        return self.get_drone(warehouse_id, drone_id) is not None
