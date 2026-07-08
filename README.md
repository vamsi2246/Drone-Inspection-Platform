# Drone Inspection Platform Backend Service

Production-ready serverless backend service built in Python 3.11+ using the AWS Serverless Application Model (SAM). This service manages warehouses, drones, inspections, and inspection images on AWS. It uses Single Table Design in DynamoDB, Clean Architecture layers, strict input validation with Pydantic, and secure, direct S3 uploads via pre-signed URLs.

---

## 📖 Table of Contents
1. [Project Overview](#project-overview)
2. [Architecture & Diagrams](#architecture--diagrams)
3. [Technology Stack](#technology-stack)
4. [Folder Structure](#folder-structure)
5. [DynamoDB Single Table Design](#dynamodb-single-table-design)
6. [Access Patterns](#access-patterns)
7. [Input Validation & Error Handling](#input-validation--error-handling)
8. [Setup & Local Development](#setup--local-development)
9. [Deployment (AWS SAM)](#deployment-aws-sam)
10. [API Documentation & Examples](#api-documentation--examples)
11. [Design Decisions & Trade-offs](#design-decisions--trade-offs)
12. [Future Improvements](#future-improvements)

---

## Project Overview
This service coordinates drone inspection workflows. It allows creating inspections linked to specific warehouses and drones, fetching paginated inspections filtered by status and sorted by ID, generating secure S3 pre-signed upload URLs for inspection images (so massive files never flow through Lambda compute limits), and listing uploaded image metadata.

---

## Architecture & Diagrams

### Architecture Diagram
Describes how clients interact with AWS Serverless resources.

```mermaid
graph TD
    Client[Client / Frontend / Postman] -->|HTTPS REST Request| APIGW[Amazon API Gateway]
    APIGW -->|Proxy Integration| Lambda[AWS Lambda Functions]
    Lambda -->|Get/Put/Query| DynamoDB[Amazon DynamoDB Single Table]
    Lambda -->|Pre-signed PUT URL| S3[Amazon S3 Image Bucket]
    Client -->|Direct Binary Upload| S3
```

### Sequence Diagram: Create Inspection & Upload Image
Illustrates the chronological interaction between layers and services.

```mermaid
sequence_code
Client -> API Gateway: POST /inspections
API Gateway -> Lambda Handler: Invoke handler(event)
Lambda Handler -> Schema/Validator: Validate JSON body (Pydantic)
Schema/Validator -> Lambda Handler: Validated CreateInspectionRequest
Lambda Handler -> Service Layer: create_inspection(warehouse_id, drone_id, title, desc)
Service Layer -> Warehouse Repo: exists(warehouse_id)
Warehouse Repo -> DynamoDB: GetItem
DynamoDB -> Warehouse Repo: Item / None
Service Layer -> Drone Repo: exists(warehouse_id, drone_id)
Drone Repo -> DynamoDB: GetItem
DynamoDB -> Drone Repo: Item / None
Service Layer -> Inspection Repo: create_inspection(inspection)
Inspection Repo -> DynamoDB: PutItem (Primary & Lookup items)
Service Layer -> Lambda Handler: return inspectionId & status
Lambda Handler -> API Gateway: Return 201 Created Response
API Gateway -> Client: JSON response

Client -> API Gateway: POST /inspections/{id}/upload-url
API Gateway -> Lambda Handler: Invoke handler(event)
Lambda Handler -> Service Layer: generate_upload_url(inspection_id, contentType, fileName)
Service Layer -> Inspection Repo: get_inspection_by_id_only(inspection_id)
Inspection Repo -> DynamoDB: GetItem (Lookup item)
Service Layer -> S3 Client: generate_presigned_url(ClientMethod='put_object')
S3 Client -> Service Layer: Pre-signed Upload URL
Service Layer -> Image Repo: create_image(image_metadata)
Image Repo -> DynamoDB: PutItem
Service Layer -> Lambda Handler: return uploadUrl, key, imageId
Lambda Handler -> API Gateway: Return 200 OK
API Gateway -> Client: Return pre-signed uploadUrl & key
Client -> S3 Bucket: HTTP PUT binary data directly to S3
```

### Entity Relationship Diagram (ERD)
The logical relationships between core business entities.

```mermaid
erDiagram
    Warehouse ||--o{ Drone : "has many"
    Warehouse ||--o{ Inspection : "has many"
    Drone ||--o{ Inspection : "performs"
    Inspection ||--o{ Image : "contains many"

    Warehouse {
        string warehouseId PK
        string name
        string location
        string createdAt
        string updatedAt
    }
    Drone {
        string droneId PK
        string warehouseId FK
        string model
        string serialNumber
        string status
        string createdAt
        string updatedAt
    }
    Inspection {
        string inspectionId PK
        string warehouseId FK
        string droneId FK
        string title
        string description
        string status
        string createdAt
        string updatedAt
    }
    Image {
        string imageId PK
        string inspectionId FK
        string bucket
        string key
        string contentType
        string createdAt
    }
```

### Deployment Diagram
Depicts AWS infrastructure resource relationships.

```mermaid
graph TB
    subgraph VPC / Cloud
        S3[Amazon S3 Bucket]
        DDB[(Amazon DynamoDB Table)]
        IAM[IAM Execution Roles]
        Logs[CloudWatch Logs]
    end
    APIGW[Amazon API Gateway REST API] --> CreateInspection[Create Inspection Lambda]
    APIGW --> ListWarehouse[List Warehouse Inspections Lambda]
    APIGW --> ListDrone[List Drone Inspections Lambda]
    APIGW --> UploadUrl[Generate Upload URL Lambda]
    APIGW --> ListImages[List Images Lambda]
    APIGW --> HealthCheck[Health Check Lambda]

    CreateInspection --> DDB
    ListWarehouse --> DDB
    ListDrone --> DDB
    UploadUrl --> DDB
    UploadUrl --> S3
    ListImages --> DDB

    CreateInspection --> Logs
    ListWarehouse --> Logs
    ListDrone --> Logs
    UploadUrl --> Logs
    ListImages --> Logs
    
    CreateInspection -.-> IAM
    ListWarehouse -.-> IAM
    ListDrone -.-> IAM
    UploadUrl -.-> IAM
    ListImages -.-> IAM
```

---

## Technology Stack
- **Python 3.11+**
- **AWS Lambda** (Compute)
- **Amazon API Gateway** (REST API)
- **Amazon DynamoDB** (NoSQL Database)
- **Amazon S3** (Object Storage)
- **AWS SAM** (Serverless Application Model IaC)
- **Pydantic** (Data Validation & Settings)
- **Boto3** (AWS SDK)
- **Pytest & Moto** (Testing & Mocking)

---

## Folder Structure
```
drone-inspection-backend/
├── README.md                      # Professional project documentation
├── template.yaml                  # AWS SAM infrastructure definition
├── samconfig.toml                 # SAM deployment configuration
├── requirements.txt               # Lambda runtime dependencies
├── requirements-dev.txt           # Testing & local dev dependencies
├── pyproject.toml                 # Pytest, black & tool configs
├── .env.example                   # Local environment variable template
├── .gitignore                     # Git ignored files
├── postman_collection.json        # Standard Postman API collection
├── events/                        # Mock API Gateway test events
│   ├── create_inspection.json
│   ├── list_warehouse.json
│   ├── list_drone.json
│   ├── generate_upload_url.json
│   ├── list_images.json
│   └── health.json
├── src/                           # Backend Source Code
│   ├── config.py                  # Pydantic Settings configuration loader
│   ├── exceptions/                # Centralized Exception Hierarchy
│   │   ├── base.py
│   │   ├── bad_request.py
│   │   ├── not_found.py
│   │   ├── conflict.py
│   │   └── internal_server_error.py
│   ├── utils/                     # Cross-cutting Utilities
│   │   ├── constants.py
│   │   ├── logger.py
│   │   ├── response.py
│   │   ├── helpers.py
│   │   └── decorators.py          # Lambda Logger & Exception middleware
│   ├── models/                    # Pydantic Domain Models
│   │   ├── warehouse.py
│   │   ├── drone.py
│   │   ├── inspection.py
│   │   └── image.py
│   ├── schemas/                   # Validation schemas
│   │   └── validators.py
│   ├── repositories/              # Repository Layer (Data Access)
│   │   ├── warehouse_repository.py
│   │   ├── drone_repository.py
│   │   ├── inspection_repository.py
│   │   └── image_repository.py
│   ├── services/                  # Service Layer (Business Logic)
│   │   ├── inspection_service.py
│   │   └── storage_service.py
│   └── handlers/                  # Presentation Layer (Lambda entrypoints)
│       ├── create_inspection.py
│       ├── list_inspections_by_warehouse.py
│       ├── list_inspections_by_drone.py
│       ├── generate_upload_url.py
│       ├── list_images.py
│       ├── health_check.py
│       └── swagger.py             # Served OpenAPI definition
└── tests/                         # Pytest test suite
    ├── conftest.py                # Moto mock fixtures
    ├── test_validators.py
    ├── test_repositories.py
    ├── test_inspection_service.py
    ├── test_storage_service.py
    └── test_handlers.py
```

---

## DynamoDB Single Table Design
The application uses a **Single Table Design** to minimize RCU/WCU costs and fetch related entities using high-speed queries.

### Table Schema layout
- **Partition Key (PK)**: String
- **Sort Key (SK)**: String
- **GSI1PK**: Global Secondary Index 1 Partition Key (String)
- **GSI1SK**: Global Secondary Index 1 Sort Key (String)

| Entity | PK | SK | GSI1PK | GSI1SK |
| :--- | :--- | :--- | :--- | :--- |
| **Warehouse** | `WAREHOUSE#{warehouseId}` | `METADATA` | — | — |
| **Drone** | `WAREHOUSE#{warehouseId}` | `DRONE#{droneId}` | — | — |
| **Inspection (Primary)** | `WAREHOUSE#{warehouseId}` | `INSPECTION#{inspectionId}` | `DRONE#{droneId}` | `INSPECTION#{inspectionId}` |
| **Inspection (Lookup)** | `INSPECTION#{inspectionId}` | `METADATA` | — | — |
| **Image** | `INSPECTION#{inspectionId}` | `IMAGE#{imageId}` | — | — |

*Note: The **Inspection (Lookup)** record allows direct lookups on `inspection_id` without using Scan operations, ensuring the application adheres strictly to the "Never use Scan. Always use Query/GetItem" design rule.*

---

## Access Patterns

1. **Get Warehouse**: `GetItem` with `PK = WAREHOUSE#{warehouseId}`, `SK = METADATA`.
2. **Get Drone**: `GetItem` with `PK = WAREHOUSE#{warehouseId}`, `SK = DRONE#{droneId}`.
3. **Get Inspection (direct)**: `GetItem` with `PK = INSPECTION#{inspectionId}`, `SK = METADATA`.
4. **Create Inspection**: `PutItem` for two records (the primary relationship item under Warehouse partition, and the direct lookup item under Inspection partition).
5. **List Inspections by Warehouse**: `Query` with `PK = WAREHOUSE#{warehouseId}` and `SK` beginning with `INSPECTION#`.
6. **List Inspections by Drone**: GSI1 `Query` with `GSI1PK = DRONE#{droneId}` and `GSI1SK` beginning with `INSPECTION#`.
7. **Generate S3 Upload URL**: `GetItem` to verify inspection exists, followed by `PutItem` to store image metadata with `PK = INSPECTION#{inspectionId}` and `SK = IMAGE#{imageId}`.
8. **List Images**: `Query` with `PK = INSPECTION#{inspectionId}` and `SK` beginning with `IMAGE#`.

---

## Input Validation & Error Handling

### Input Validation
Input validation is done inside the **Schemas** layer using **Pydantic**.
We check for:
- Required parameters (`warehouseId`, `droneId`, `title`, `description`).
- Entity prefix compliance and UUID formats.
- String length limits (e.g. title max 200, description max 1000).
- Acceptable MIME types for S3 image uploads (`image/png`, `image/jpeg`, etc.).

### Error Handling
The `@lambda_handler_decorator` provides a centralized exception translation mechanism:
- **ValidationError** (Pydantic): Catches all request validation errors and returns `422 Unprocessable Entity` with details about invalid fields.
- **AppException** (Domain Exceptions):
  - `BadRequestException` -> Returns `400 Bad Request`
  - `NotFoundException` -> Returns `404 Not Found`
  - `ConflictException` -> Returns `409 Conflict`
- **Generic Python Exception**: Catches unhandled code crashes, logs full tracebacks to CloudWatch, and returns `500 Internal Server Error`.

---

## Setup & Local Development

### Prerequisites
- Python 3.11+
- AWS CLI configured
- AWS SAM CLI installed

### Installation & Virtual Env
```bash
# Clone the repository
git clone https://github.com/your-repo/drone-inspection-backend.git
cd drone-inspection-backend

# Set up virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements-dev.txt
```

### Running Tests
To run the full test suite with code coverage analysis:
```bash
python -m pytest tests/ -v
```

---

## Deployment (AWS SAM)

To deploy the stack directly onto AWS:
```bash
# Build Lambda functions
sam build

# Run guided deployment (first time)
sam deploy --guided
```
Subsequent deploys can run simply:
```bash
sam deploy
```

Once deployment completes, the outputs will show the API Gateway Endpoint URL, DynamoDB Table Name, and S3 Bucket Name.

### Seeding Initial Data
Before calling the APIs, you must write a Warehouse and a Drone record into DynamoDB. You can do this using the AWS CLI:

```bash
# Set variables
TABLE_NAME="DroneInspectionTable-development"

# 1. Create Warehouse
aws dynamodb put-item \
  --table-name $TABLE_NAME \
  --item '{"PK": {"S": "WAREHOUSE#warehouse-1"}, "SK": {"S": "METADATA"}, "entity_type": {"S": "WAREHOUSE"}, "warehouseId": {"S": "warehouse-1"}, "name": {"S": "Austin North Hub"}, "location": {"S": "Austin, TX"}, "createdAt": {"S": "2025-01-01T00:00:00Z"}, "updatedAt": {"S": "2025-01-01T00:00:00Z"}}'

# 2. Create Drone
aws dynamodb put-item \
  --table-name $TABLE_NAME \
  --item '{"PK": {"S": "WAREHOUSE#warehouse-1"}, "SK": {"S": "DRONE#drone-3"}, "entity_type": {"S": "DRONE"}, "warehouseId": {"S": "warehouse-1"}, "droneId": {"S": "drone-3"}, "model": {"S": "DJI Matrice 300"}, "serialNumber": {"S": "SN-MATRICE-999"}, "status": {"S": "active"}, "createdAt": {"S": "2025-01-01T00:00:00Z"}, "updatedAt": {"S": "2025-01-01T00:00:00Z"}}'
```

---

## API Documentation & Examples

Refer to `/swagger` endpoint on your deployed API for the OpenAPI JSON definition.

### 1. Create Inspection
- **Route**: `POST /inspections`
- **Request Body**:
  ```json
  {
    "warehouseId": "warehouse-1",
    "droneId": "drone-3",
    "title": "Roof damage inspection",
    "description": "Checking roof cracks"
  }
  ```
- **Response (201 Created)**:
  ```json
  {
    "success": true,
    "message": "Inspection created successfully",
    "data": {
      "inspectionId": "INS-d09618c7-43fb-464a-9ef8-e047535b7194",
      "status": "created"
    }
  }
  ```

### 2. List Warehouse Inspections
- **Route**: `GET /warehouses/{warehouseId}/inspections`
- **Query Params**: `limit=10`, `sortOrder=desc`, `status=created`
- **Response (200 OK)**:
  ```json
  {
    "success": true,
    "message": "Warehouse inspections retrieved successfully",
    "data": {
      "inspections": [
        {
          "inspectionId": "INS-d09618c7-43fb-464a-9ef8-e047535b7194",
          "warehouseId": "warehouse-1",
          "droneId": "drone-3",
          "title": "Roof damage inspection",
          "description": "Checking roof cracks",
          "status": "created",
          "createdAt": "2026-07-07T23:00:00Z",
          "updatedAt": "2026-07-07T23:00:00Z"
        }
      ],
      "nextToken": "eyJQSyI6..."
    }
  }
  ```

### 3. Generate S3 Upload URL
- **Route**: `POST /inspections/{inspectionId}/upload-url`
- **Request Body** (optional):
  ```json
  {
    "contentType": "image/png",
    "fileName": "sector_4.png"
  }
  ```
- **Response (200 OK)**:
  ```json
  {
    "success": true,
    "message": "Pre-signed upload URL generated successfully",
    "data": {
      "uploadUrl": "https://drone-inspection-images.s3.amazonaws.com/images/...",
      "key": "images/INS-d09618c7-43fb-464a-9ef8-e047535b7194/IMG-1a2b3c4d.png",
      "imageId": "IMG-1a2b3c4d"
    }
  }
  ```

---

## Design Decisions & Trade-offs

### 1. Dual-Write Lookup Item for Inspections
- **Decision**: To look up an inspection by `inspectionId` alone (needed when generating S3 pre-signed upload URLs and listing images), we write a lookup item `PK = INSPECTION#{inspectionId}`, `SK = METADATA` at the same time we write the primary `PK = WAREHOUSE#{warehouseId}`, `SK = INSPECTION#{inspectionId}` record.
- **Trade-off**: This duplicates space in DynamoDB. However, it completely avoids executing **Scan** operations across the table, maintaining O(1) performance guarantees and satisfying the rule "Never use Scan. Always use Query."

### 2. S3 Pre-Signed Upload URLs
- **Decision**: S3 pre-signed URLs let clients upload raw binaries (up to 5GB) directly to S3.
- **Trade-off**: Requires the client to coordinate the upload. However, this protects AWS Lambda compute resources from memory crashes, network bandwidth costs, and the 6MB API Gateway payload limit.

### 3. Centralized Handler Decorators
- **Decision**: Handlers are decorated with `@lambda_handler_decorator`.
- **Trade-off**: Adds a level of abstraction. However, it removes repetitive try-except boilerplates, guarantees structured JSON formatting on all CloudWatch log entries, and handles standard formatting of Pydantic exceptions automatically.

---

## Future Improvements
- **DynamoDB Transaction Writes**: Implement `TransactWriteItems` when creating inspections to guarantee atomic writes of both primary and lookup items.
- **S3 Event Notifications**: Set up an S3 trigger on file upload to update the image status from `pending` to `completed` in DynamoDB.
- **Cognito Integration**: Secure API Gateway using a Cognito User Pool authorizer to enforce role-based access.
