"""
Image Repository.
"""
from typing import Optional, Dict, Any, List
import boto3
from boto3.dynamodb.conditions import Key
from src.config import settings
from src.models.image import Image
from src.utils.constants import PK_PREFIX_INSPECTION, SK_PREFIX_IMAGE

class ImageRepository:
    def __init__(self, table: Optional[Any] = None) -> None:
        if table is not None:
            self.table = table
        else:
            db = boto3.resource("dynamodb", region_name=settings.aws_region)
            self.table = db.Table(settings.dynamodb_table_name)

    def create_image(self, image: Image) -> None:
        """
        Saves image metadata to DynamoDB.
        """
        self.table.put_item(Item=image.to_dynamo_item())

    def list_by_inspection(
        self,
        inspection_id: str,
        limit: int,
        exclusive_start_key: Optional[Dict[str, Any]] = None
    ) -> tuple[List[Image], Optional[Dict[str, Any]]]:
        """
        Lists image metadata for an inspection using Query.
        """
        pk = f"{PK_PREFIX_INSPECTION}{inspection_id}"
        sk_prefix = SK_PREFIX_IMAGE

        key_expression = Key("PK").eq(pk) & Key("SK").begins_with(sk_prefix)

        query_params: Dict[str, Any] = {
            "KeyConditionExpression": key_expression,
            "ScanIndexForward": True
        }
        
        if limit:
            query_params["Limit"] = limit
        if exclusive_start_key:
            query_params["ExclusiveStartKey"] = exclusive_start_key

        response = self.table.query(**query_params)
        items = response.get("Items", [])
        last_evaluated_key = response.get("LastEvaluatedKey")

        images = [Image.from_dynamo_item(item) for item in items]
        return images, last_evaluated_key
