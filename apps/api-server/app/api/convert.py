import io
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from app.core.security import get_current_user, User
from app.schemas.convert import ConvertResponse
from app.services.project_storage import create_project_from_zip
from app.core.config import settings

router = APIRouter()


@router.post("/convert", response_model=ConvertResponse)
async def convert_upload(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
) -> ConvertResponse:
    """
    Accept multipart/form-data with a .zip file (JSON composition + images).
    Validates JSON, saves project, generates index.html. Returns projectId and previewUrl.
    """
    if not file.filename or not file.filename.lower().endswith(".zip"):
        raise HTTPException(400, detail="File must be a .zip archive")
    try:
        content = await file.read()
        project_id, _ = create_project_from_zip(io.BytesIO(content), current_user.id)
        preview_url = f"{settings.PREVIEW_BASE_URL}/project/{project_id}"
        return ConvertResponse(projectId=project_id, previewUrl=preview_url)
    except ValueError as e:
        raise HTTPException(400, detail=str(e))
