"""
Drone Domain Model.
"""
from typing import Dict, Any
from pydantic import BaseModel, Field
from src.utils.constants import PK_PREFIX_WAREHOUSE, SK_PREFIX_DRONE

class Drone(BaseModel):
    drone_id: str = Field(..., alias="droneId")
    warehouse_id: str = Field(..., alias="warehouseId")
    model: str
    serial_number: str = Field(..., alias="serialNumber")
    status: str
    created_at: str = Field(..., alias="createdAt")
    updated_at: str = Field(..., alias="updatedAt")

    def to_dynamo_item(self) -> Dict[str, Any]:
        """
        Converts the Drone domain object to a DynamoDB single-table item.
        """
        pk = f"{PK_PREFIX_WAREHOUSE}{self.warehouse_id}"
        sk = f"{SK_PREFIX_DRONE}{self.drone_id}"
        
        return {
            "PK": pk,
            "SK": sk,
            "entity_type": "DRONE",
            "droneId": self.drone_id,
            "warehouseId": self.warehouse_id,
            "model": self.model,
            "serialNumber": self.serial_number,
            "status": self.status,
            "createdAt": self.created_at,
            "updatedAt": self.updated_at
        }

    @classmethod
    def from_dynamo_item(cls, item: Dict[str, Any]) -> "Drone":
        """
        Parses a Drone domain object from a DynamoDB item.
        """
        return cls(
            droneId=item["droneId"],
            warehouseId=item["warehouseId"],
            model=item["model"],
            serialNumber=item["serialNumber"],
            status=item["status"],
            createdAt=item["createdAt"],
            updatedAt=item["updatedAt"]
        )
