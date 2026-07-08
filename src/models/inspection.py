"""
Inspection Domain Model.
"""
from typing import Dict, Any
from pydantic import BaseModel, Field
from src.utils.constants import (
    PK_PREFIX_WAREHOUSE,
    SK_PREFIX_INSPECTION,
    GSI1_PK_PREFIX_DRONE,
    GSI1_SK_PREFIX_INSPECTION
)

class Inspection(BaseModel):
    inspection_id: str = Field(..., alias="inspectionId")
    warehouse_id: str = Field(..., alias="warehouseId")
    drone_id: str = Field(..., alias="droneId")
    title: str
    description: str
    status: str
    created_at: str = Field(..., alias="createdAt")
    updated_at: str = Field(..., alias="updatedAt")

    def to_dynamo_item(self) -> Dict[str, Any]:
        """
        Converts the Inspection domain object to a DynamoDB single-table item.
        Includes GSI1 fields for querying by Drone.
        """
        pk = f"{PK_PREFIX_WAREHOUSE}{self.warehouse_id}"
        sk = f"{SK_PREFIX_INSPECTION}{self.inspection_id}"
        gsi1_pk = f"{GSI1_PK_PREFIX_DRONE}{self.drone_id}"
        gsi1_sk = f"{GSI1_SK_PREFIX_INSPECTION}{self.inspection_id}"
        
        return {
            "PK": pk,
            "SK": sk,
            "GSI1PK": gsi1_pk,
            "GSI1SK": gsi1_sk,
            "entity_type": "INSPECTION",
            "inspectionId": self.inspection_id,
            "warehouseId": self.warehouse_id,
            "droneId": self.drone_id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "createdAt": self.created_at,
            "updatedAt": self.updated_at
        }

    @classmethod
    def from_dynamo_item(cls, item: Dict[str, Any]) -> "Inspection":
        """
        Parses an Inspection domain object from a DynamoDB item.
        """
        return cls(
            inspectionId=item["inspectionId"],
            warehouseId=item["warehouseId"],
            droneId=item["droneId"],
            title=item["title"],
            description=item["description"],
            status=item["status"],
            createdAt=item["createdAt"],
            updatedAt=item["updatedAt"]
        )
