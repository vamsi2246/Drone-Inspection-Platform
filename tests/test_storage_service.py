"""
Unit tests for the StorageService layer.
"""
from typing import Any
import pytest
from src.services.storage_service import StorageService
from src.repositories.image_repository import ImageRepository
from src.repositories.inspection_repository import InspectionRepository
from src.models.inspection import Inspection
from src.exceptions.not_found import NotFoundException

@pytest.fixture
def setup_storage(mock_dynamodb: Any, mock_s3: Any) -> tuple[StorageService, ImageRepository, InspectionRepository]:
    img_repo = ImageRepository(table=mock_dynamodb)
    insp_repo = InspectionRepository(table=mock_dynamodb)
    service = StorageService(image_repo=img_repo, inspection_repo=insp_repo, s3_client=mock_s3)
    return service, img_repo, insp_repo

def test_generate_upload_url_success(setup_storage: tuple) -> None:
    service, img_repo, insp_repo = setup_storage

    # Seed inspection lookup item
    insp_repo.create_inspection(Inspection(
        inspectionId="INS-11111111-2222-3333-4444-555555555555",
        warehouseId="warehouse-1",
        droneId="drone-1",
        title="Inspection A",
        description="Desc A",
        status="created",
        createdAt="2025-01-01T00:00:00Z",
        updatedAt="2025-01-01T00:00:00Z"
    ))

    result = service.generate_upload_url(
        inspection_id="INS-11111111-2222-3333-4444-555555555555",
        content_type="image/jpeg",
        file_name="damage.jpg"
    )

    assert "uploadUrl" in result
    assert "key" in result
    assert "imageId" in result
    assert "test-drone-inspection-images" in result["uploadUrl"]
    assert result["key"].startswith("images/INS-11111111-2222-3333-4444-555555555555/")

    # Verify metadata created
    images, _ = img_repo.list_by_inspection("INS-11111111-2222-3333-4444-555555555555", limit=10)
    assert len(images) == 1
    assert images[0].image_id == result["imageId"]

def test_generate_upload_url_inspection_not_found(setup_storage: tuple) -> None:
    service, _, _ = setup_storage
    with pytest.raises(NotFoundException):
        service.generate_upload_url(inspection_id="INS-non-existent")

def test_list_images_success(setup_storage: tuple) -> None:
    service, img_repo, insp_repo = setup_storage

    # Seed inspection lookup item
    insp_repo.create_inspection(Inspection(
        inspectionId="inspection-123",
        warehouseId="warehouse-1",
        droneId="drone-1",
        title="Inspection A",
        description="Desc A",
        status="created",
        createdAt="2025-01-01T00:00:00Z",
        updatedAt="2025-01-01T00:00:00Z"
    ))

    # Generate upload url which also creates image metadata
    service.generate_upload_url("inspection-123", "image/png", "crack.png")

    result = service.list_images("inspection-123", limit=5)
    assert len(result["images"]) == 1
    assert result["images"][0]["contentType"] == "image/png"
    assert result["images"][0]["bucket"] == "test-drone-inspection-images"

def test_list_images_inspection_not_found(setup_storage: tuple) -> None:
    service, _, _ = setup_storage
    with pytest.raises(NotFoundException):
        service.list_images("INS-non-existent")
