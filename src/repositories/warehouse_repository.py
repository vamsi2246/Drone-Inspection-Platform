"""
Warehouse Repository.
"""
from typing import Optional, Dict, Any
import boto3
from src.config import settings
from src.models.warehouse import Warehouse
from src.utils.constants import PK_PREFIX_WAREHOUSE, SK_METADATA

class WarehouseRepository:
    def __init__(self, table: Optional[Any] = None) -> None:
        if table is not None:
            self.table = table
        else:
            db = boto3.resource("dynamodb", region_name=settings.aws_region)
            self.table = db.Table(settings.dynamodb_table_name)

    def get_warehouse(self, warehouse_id: str) -> Optional[Warehouse]:
        """
        Retrieves a warehouse by its ID.
        """
        pk = f"{PK_PREFIX_WAREHOUSE}{warehouse_id}"
        sk = SK_METADATA
        
        response = self.table.get_item(
            Key={
                "PK": pk,
                "SK": sk
            }
        )
        item = response.get("Item")
        if not item:
            return None
        return Warehouse.from_dynamo_item(item)

    def create_warehouse(self, warehouse: Warehouse) -> None:
        """
        Creates/saves a warehouse.
        """
        self.table.put_item(Item=warehouse.to_dynamo_item())

    def exists(self, warehouse_id: str) -> bool:
        """
        Checks if a warehouse exists.
        """
        return self.get_warehouse(warehouse_id) is not None
