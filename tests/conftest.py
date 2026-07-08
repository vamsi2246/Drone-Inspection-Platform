"""
Common pytest fixtures for testing the Drone Inspection Platform backend.
Uses moto to mock DynamoDB and S3 services.
"""
import os
import sys
from typing import Generator, Any

# Ensure src path is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Set mock env variables before importing settings
os.environ["AWS_REGION"] = "us-east-1"
os.environ["DYNAMODB_TABLE_NAME"] = "TestDroneInspectionTable"
os.environ["S3_BUCKET_NAME"] = "test-drone-inspection-images"
os.environ["S3_PRESIGNED_URL_EXPIRY"] = "600"
os.environ["LOG_LEVEL"] = "INFO"
os.environ["ENVIRONMENT"] = "testing"

import pytest
import boto3
from moto import mock_aws

@pytest.fixture
def aws_credentials() -> None:
    """Mocked AWS Credentials for moto."""
    os.environ["AWS_ACCESS_KEY_ID"] = "testing"
    os.environ["AWS_SECRET_ACCESS_KEY"] = "testing"
    os.environ["AWS_SECURITY_TOKEN"] = "testing"
    os.environ["AWS_SESSION_TOKEN"] = "testing"
    os.environ["AWS_DEFAULT_REGION"] = "us-east-1"

@pytest.fixture
def mock_dynamodb(aws_credentials: None) -> Generator[Any, None, None]:
    """Mocked DynamoDB client & table creation."""
    with mock_aws():
        db = boto3.resource("dynamodb", region_name="us-east-1")
        table = db.create_table(
            TableName="TestDroneInspectionTable",
            KeySchema=[
                {"AttributeName": "PK", "KeyType": "HASH"},
                {"AttributeName": "SK", "KeyType": "RANGE"}
            ],
            AttributeDefinitions=[
                {"AttributeName": "PK", "AttributeType": "S"},
                {"AttributeName": "SK", "AttributeType": "S"},
                {"AttributeName": "GSI1PK", "AttributeType": "S"},
                {"AttributeName": "GSI1SK", "AttributeType": "S"}
            ],
            GlobalSecondaryIndexes=[
                {
                    "IndexName": "GSI1",
                    "KeySchema": [
                        {"AttributeName": "GSI1PK", "KeyType": "HASH"},
                        {"AttributeName": "GSI1SK", "KeyType": "RANGE"}
                    ],
                    "Projection": {"ProjectionType": "ALL"}
                }
            ],
            BillingMode="PAY_PER_REQUEST"
        )
        yield table

@pytest.fixture
def mock_s3(aws_credentials: None) -> Generator[Any, None, None]:
    """Mocked S3 client & bucket creation."""
    with mock_aws():
        s3 = boto3.client("s3", region_name="us-east-1")
        s3.create_bucket(Bucket="test-drone-inspection-images")
        yield s3

@pytest.fixture
def mock_context() -> Any:
    """Mock Lambda context."""
    class MockContext:
        def __init__(self) -> None:
            self.aws_request_id = "test-request-id-1234"
            self.function_name = "test-lambda-function"
    return MockContext()
