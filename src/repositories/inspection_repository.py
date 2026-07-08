"""
Inspection Repository.
"""
from typing import Optional, Dict, Any, List
import boto3
from boto3.dynamodb.conditions import Key, Attr
from src.config import settings
from src.models.inspection import Inspection
from src.utils.constants import (
    PK_PREFIX_WAREHOUSE,
    SK_PREFIX_INSPECTION,
    GSI1_NAME,
    GSI1_PK_PREFIX_DRONE,
    GSI1_SK_PREFIX_INSPECTION,
    SK_METADATA
)
from src.utils.logger import get_logger

logger = get_logger("InspectionRepository")

class InspectionRepository:
    def __init__(self, table: Optional[Any] = None) -> None:
        if table is not None:
            self.table = table
        else:
            db = boto3.resource("dynamodb", region_name=settings.aws_region)
            self.table = db.Table(settings.dynamodb_table_name)

    def create_inspection(self, inspection: Inspection) -> None:
        """
        Creates an inspection.
        To support strict single-table access patterns without scanning:
        1. Write the main entity item: PK = WAREHOUSE#{warehouseId}, SK = INSPECTION#{inspectionId}
           (supports listing inspections by warehouse, and GSI1 queries by drone)
        2. Write a lookup item: PK = INSPECTION#{inspectionId}, SK = METADATA
           (supports direct lookup of the inspection and checking its existence)
        """
        item = inspection.to_dynamo_item()
        
        # 1. Primary Item
        self.table.put_item(Item=item)

        # 2. Lookup Item (Duplicate record for direct primary key lookup by inspection_id)
        lookup_item = item.copy()
        lookup_item["PK"] = f"INSPECTION#{inspection.inspection_id}"
        lookup_item["SK"] = SK_METADATA
        # Remove GSI1 keys from lookup item to prevent duplicate index entries
        lookup_item.pop("GSI1PK", None)
        lookup_item.pop("GSI1SK", None)
        
        self.table.put_item(Item=lookup_item)

    def get_inspection_by_id(self, warehouse_id: str, inspection_id: str) -> Optional[Inspection]:
        """
        Retrieves an inspection by warehouse ID and inspection ID.
        """
        pk = f"{PK_PREFIX_WAREHOUSE}{warehouse_id}"
        sk = f"{SK_PREFIX_INSPECTION}{inspection_id}"
        
        response = self.table.get_item(
            Key={
                "PK": pk,
                "SK": sk
            }
        )
        item = response.get("Item")
        if not item:
            return None
        return Inspection.from_dynamo_item(item)

    def get_inspection_by_id_only(self, inspection_id: str) -> Optional[Inspection]:
        """
        Retrieves an inspection by inspection ID alone (using the direct lookup item).
        Guarantees no scans are used.
        """
        pk = f"INSPECTION#{inspection_id}"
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
        return Inspection.from_dynamo_item(item)

    def list_by_warehouse(
        self,
        warehouse_id: str,
        limit: int,
        exclusive_start_key: Optional[Dict[str, Any]] = None,
        sort_order: str = "asc",
        status: Optional[str] = None
    ) -> tuple[List[Inspection], Optional[Dict[str, Any]]]:
        """
        Lists inspections for a warehouse using Query.
        Supports pagination, filtering by status, and sorting.
        """
        pk = f"{PK_PREFIX_WAREHOUSE}{warehouse_id}"
        sk_prefix = SK_PREFIX_INSPECTION
        
        key_expression = Key("PK").eq(pk) & Key("SK").begins_with(sk_prefix)
        scan_index_forward = (sort_order.lower() == "asc")

        query_params: Dict[str, Any] = {
            "KeyConditionExpression": key_expression,
            "ScanIndexForward": scan_index_forward
        }
        
        if limit:
            query_params["Limit"] = limit
        if exclusive_start_key:
            query_params["ExclusiveStartKey"] = exclusive_start_key
        if status:
            query_params["FilterExpression"] = Attr("status").eq(status)

        response = self.table.query(**query_params)
        items = response.get("Items", [])
        last_evaluated_key = response.get("LastEvaluatedKey")

        inspections = [Inspection.from_dynamo_item(item) for item in items]
        return inspections, last_evaluated_key

    def list_by_drone(
        self,
        drone_id: str,
        limit: int,
        exclusive_start_key: Optional[Dict[str, Any]] = None,
        sort_order: str = "asc",
        status: Optional[str] = None
    ) -> tuple[List[Inspection], Optional[Dict[str, Any]]]:
        """
        Lists inspections for a drone using GSI1 Query.
        Supports pagination, filtering by status, and sorting.
        """
        gsi1_pk = f"{GSI1_PK_PREFIX_DRONE}{drone_id}"
        gsi1_sk_prefix = GSI1_SK_PREFIX_INSPECTION
        
        key_expression = Key("GSI1PK").eq(gsi1_pk) & Key("GSI1SK").begins_with(gsi1_sk_prefix)
        scan_index_forward = (sort_order.lower() == "asc")

        query_params: Dict[str, Any] = {
            "IndexName": GSI1_NAME,
            "KeyConditionExpression": key_expression,
            "ScanIndexForward": scan_index_forward
        }
        
        if limit:
            query_params["Limit"] = limit
        if exclusive_start_key:
            query_params["ExclusiveStartKey"] = exclusive_start_key
        if status:
            query_params["FilterExpression"] = Attr("status").eq(status)

        response = self.table.query(**query_params)
        items = response.get("Items", [])
        last_evaluated_key = response.get("LastEvaluatedKey")

        inspections = [Inspection.from_dynamo_item(item) for item in items]
        return inspections, last_evaluated_key
