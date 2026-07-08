"""
Centralized Configuration for Drone Inspection Platform.
Uses Pydantic BaseModel to load and validate environment configuration.
"""
import os
from typing import Set
from pydantic import BaseModel, Field

class AppConfig(BaseModel):
    aws_region: str = Field(default="us-east-1", alias="AWS_REGION")
    dynamodb_table_name: str = Field(default="DroneInspectionTable", alias="DYNAMODB_TABLE_NAME")
    s3_bucket_name: str = Field(default="drone-inspection-images", alias="S3_BUCKET_NAME")
    s3_presigned_url_expiry: int = Field(default=600, alias="S3_PRESIGNED_URL_EXPIRY")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    environment: str = Field(default="development", alias="ENVIRONMENT")
    default_page_size: int = Field(default=20, alias="DEFAULT_PAGE_SIZE")
    max_page_size: int = Field(default=100, alias="MAX_PAGE_SIZE")
    cors_allowed_origins: str = Field(default="*", alias="CORS_ALLOWED_ORIGINS")

    @property
    def cors_origins_set(self) -> Set[str]:
        return {origin.strip() for origin in self.cors_allowed_origins.split(",") if origin.strip()}

# Factory to build configuration from actual environment variables
def load_config() -> AppConfig:
    # Read environment variables using their exact name
    return AppConfig(
        AWS_REGION=os.environ.get("AWS_REGION", "us-east-1"),
        DYNAMODB_TABLE_NAME=os.environ.get("DYNAMODB_TABLE_NAME", "DroneInspectionTable"),
        S3_BUCKET_NAME=os.environ.get("S3_BUCKET_NAME", "drone-inspection-images"),
        S3_PRESIGNED_URL_EXPIRY=int(os.environ.get("S3_PRESIGNED_URL_EXPIRY", "600")),
        LOG_LEVEL=os.environ.get("LOG_LEVEL", "INFO"),
        ENVIRONMENT=os.environ.get("ENVIRONMENT", "development"),
        DEFAULT_PAGE_SIZE=int(os.environ.get("DEFAULT_PAGE_SIZE", "20")),
        MAX_PAGE_SIZE=int(os.environ.get("MAX_PAGE_SIZE", "100")),
        CORS_ALLOWED_ORIGINS=os.environ.get("CORS_ALLOWED_ORIGINS", "*")
    )

# Instantiate singleton config
settings = load_config()
