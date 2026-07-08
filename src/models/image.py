"""
Image Metadata Domain Model.
"""
from typing import Dict, Any
from pydantic import BaseModel, Field
from src.utils.constants import PK_PREFIX_INSPECTION, SK_PREFIX_IMAGE

class Image(BaseModel):
    image_id: str = Field(..., alias="imageId")
    inspection_id: str = Field(..., alias="inspectionId")
    bucket: str
    key: str
    content_type: str = Field(..., alias="contentType")
    created_at: str = Field(..., alias="createdAt")

    def to_dynamo_item(self) -> Dict[str, Any]:
        """
        Converts the Image domain object to a DynamoDB single-table item.
        """
        pk = f"{PK_PREFIX_INSPECTION}{self.inspection_id}"
        sk = f"{SK_PREFIX_IMAGE}{self.image_id}"
        
        return {
            "PK": pk,
            "SK": sk,
            "entity_type": "IMAGE",
            "imageId": self.image_id,
            "inspectionId": self.inspection_id,
            "bucket": self.bucket,
            "key": self.key,
            "contentType": self.content_type,
            "createdAt": self.created_at
        }

    @classmethod
    def from_dynamo_item(cls, item: Dict[str, Any]) -> "Image":
        """
        Parses an Image domain object from a DynamoDB item.
        """
        return cls(
            imageId=item["imageId"],
            inspectionId=item["inspectionId"],
            bucket=item["bucket"],
            key=item["key"],
            contentType=item["contentType"],
            createdAt=item["createdAt"]
        )
