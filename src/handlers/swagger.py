"""
Swagger OpenAPI specification handler.
GET /swagger
"""
from typing import Any, Dict
from src.utils.decorators import lambda_handler_decorator
from src.utils.response import success_response

OPENAPI_SPEC = {
  "openapi": "3.0.0",
  "info": {
    "title": "Drone Inspection Platform API",
    "version": "1.0.0",
    "description": "API Gateway spec for the Drone Inspection Platform"
  },
  "paths": {
    "/health": {
      "get": {
        "summary": "Retrieve service health status",
        "responses": {
          "200": {
            "description": "Successful operation"
          }
        }
      }
    },
    "/inspections": {
      "post": {
        "summary": "Create a drone inspection",
        "requestBody": {
          "required": True,
          "content": {
            "application/json": {
              "schema": {
                "type": "object",
                "properties": {
                  "warehouseId": {"type": "string"},
                  "droneId": {"type": "string"},
                  "title": {"type": "string"},
                  "description": {"type": "string"}
                },
                "required": ["warehouseId", "droneId", "title", "description"]
              }
            }
          }
        },
        "responses": {
          "201": {
            "description": "Created"
          },
          "400": {
            "description": "Bad Request"
          },
          "422": {
            "description": "Validation Error"
          }
        }
      }
    },
    "/warehouses/{warehouseId}/inspections": {
      "get": {
        "summary": "List inspections for a warehouse",
        "parameters": [
          {"name": "warehouseId", "in": "path", "required": True, "schema": {"type": "string"}},
          {"name": "limit", "in": "query", "required": False, "schema": {"type": "integer"}},
          {"name": "nextToken", "in": "query", "required": False, "schema": {"type": "string"}},
          {"name": "sortOrder", "in": "query", "required": False, "schema": {"type": "string"}},
          {"name": "status", "in": "query", "required": False, "schema": {"type": "string"}}
        ],
        "responses": {
          "200": {
            "description": "Successful operation"
          }
        }
      }
    },
    "/drones/{droneId}/inspections": {
      "get": {
        "summary": "List inspections for a drone",
        "parameters": [
          {"name": "droneId", "in": "path", "required": True, "schema": {"type": "string"}},
          {"name": "limit", "in": "query", "required": False, "schema": {"type": "integer"}},
          {"name": "nextToken", "in": "query", "required": False, "schema": {"type": "string"}},
          {"name": "sortOrder", "in": "query", "required": False, "schema": {"type": "string"}},
          {"name": "status", "in": "query", "required": False, "schema": {"type": "string"}}
        ],
        "responses": {
          "200": {
            "description": "Successful operation"
          }
        }
      }
    },
    "/inspections/{inspectionId}/upload-url": {
      "post": {
        "summary": "Generate S3 pre-signed upload URL for inspection image",
        "parameters": [
          {"name": "inspectionId", "in": "path", "required": True, "schema": {"type": "string"}}
        ],
        "requestBody": {
          "required": False,
          "content": {
            "application/json": {
              "schema": {
                "type": "object",
                "properties": {
                  "contentType": {"type": "string"},
                  "fileName": {"type": "string"}
                }
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Successful operation"
          }
        }
      }
    },
    "/inspections/{inspectionId}/images": {
      "get": {
        "summary": "List image metadata for an inspection",
        "parameters": [
          {"name": "inspectionId", "in": "path", "required": True, "schema": {"type": "string"}},
          {"name": "limit", "in": "query", "required": False, "schema": {"type": "integer"}},
          {"name": "nextToken", "in": "query", "required": False, "schema": {"type": "string"}}
        ],
        "responses": {
          "200": {
            "description": "Successful operation"
          }
        }
      }
    }
  }
}

@lambda_handler_decorator
def handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Returns Swagger OpenAPI Specification.
    """
    return success_response(
        body=OPENAPI_SPEC,
        status_code=200,
        message="OpenAPI spec retrieved successfully"
    )
