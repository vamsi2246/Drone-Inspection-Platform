"""
Warehouse Domain Model.
"""
from typing import Dict, Any
from pydantic import BaseModel, Field
from src.utils.constants import PK_PREFIX_WAREHOUSE, SK_METADATA

class Warehouse(BaseModel):
    warehouse_id: str = Field(..., alias="warehouseId")
    name: str
    location: str
    created_at: str = Field(..., alias="createdAt")
    updated_at: str = Field(..., alias="updatedAt")

    def to_dynamo_item(self) -> Dict[str, Any]:
        """
        Converts the Warehouse domain object to a DynamoDB single-table item.
        """
        pk = f"{PK_PREFIX_WAREHOUSE}{self.warehouse_id}"
        sk = SK_METADATA
        
        return {
            "PK": pk,
            "SK": sk,
            "entity_type": "WAREHOUSE",
            "warehouseId": self.warehouse_id,
            "name": self.name,
            "location": self.location,
            "createdAt": self.created_at,
            "updatedAt": self.updated_at
        }

    @classmethod
    def from_dynamo_item(cls, item: Dict[str, Any]) -> "Warehouse":
        """
        Parses a Warehouse domain object from a DynamoDB item.
        """
        return cls(
            warehouseId=item["warehouseId"],
            name=item["name"],
            location=item["location"],
            createdAt=item["createdAt"],
            updatedAt=item["updatedAt"]
        )
