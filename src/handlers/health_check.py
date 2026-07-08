"""
Health Check Handler.
GET /health
"""
from typing import Any, Dict
import boto3
from src.utils.decorators import lambda_handler_decorator
from src.config import settings
from src.utils.response import success_response
from src.utils.logger import get_logger

logger = get_logger("HealthCheckHandler")

@lambda_handler_decorator
def handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Returns service health status and configurations.
    """
    health_status = {
        "status": "healthy",
        "environment": settings.environment,
        "region": settings.aws_region,
        "database": {
            "table_name": settings.dynamodb_table_name,
            "status": "unknown"
        },
        "storage": {
            "bucket_name": settings.s3_bucket_name
        }
    }

    try:
        # Check if database table is accessible
        client = boto3.client("dynamodb", region_name=settings.aws_region)
        desc = client.describe_table(TableName=settings.dynamodb_table_name)
        health_status["database"]["status"] = desc.get("Table", {}).get("TableStatus", "UNKNOWN")
    except Exception as e:
        logger.warning(f"Database health check warning: {str(e)}")
        health_status["database"]["status"] = f"unreachable ({str(e)})"

    return success_response(
        body=health_status,
        status_code=200,
        message="Service health check completed"
    )
