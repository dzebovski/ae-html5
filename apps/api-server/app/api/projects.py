from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse, FileResponse
import zipfile
import io

from app.core.security import get_current_user, get_current_user_or_token_query, User
from app.services.project_storage import get_project_meta, get_project_path, list_projects_for_user

router = APIRouter()


@router.get("/projects")
async def list_projects(current_user: User = Depends(get_current_user)) -> dict:
    """List projects for the current user. Returns { projects: [{ id, name, previewUrl, createdAt }] }."""
    projects = list_projects_for_user(current_user.id)
    return {"projects": projects}


@router.get("/projects/{project_id}")
async def get_project(
    project_id: str,
    current_user: User = Depends(get_current_user),
) -> dict:
    """Return project metadata and preview/download URLs. Only for project owner."""
    meta = get_project_meta(project_id)
    if not meta:
        raise HTTPException(404, detail="Project not found")
    if meta.get("userId") != current_user.id:
        raise HTTPException(403, detail="Not authorized to access this project")
    from app.core.config import settings
    preview_url = f"{settings.PREVIEW_BASE_URL}/project/{project_id}"
    return {
        "id": project_id,
        "name": meta.get("name", "Untitled"),
        "width": meta.get("width"),
        "height": meta.get("height"),
        "sizeKb": meta.get("sizeKb", 0),
        "createdAt": meta.get("createdAt"),
        "previewUrl": preview_url,
    }


@router.get("/projects/{project_id}/preview")
async def get_project_preview(
    project_id: str,
    current_user: User = Depends(get_current_user_or_token_query),
):
    """Serve the generated index.html for iframe preview. Only for project owner."""
    meta = get_project_meta(project_id)
    if not meta:
        raise HTTPException(404, detail="Project not found")
    if meta.get("userId") != current_user.id:
        raise HTTPException(403, detail="Not authorized to access this project")
    project_path = get_project_path(project_id)
    if not project_path:
        raise HTTPException(404, detail="Project files not found")
    index_path = project_path / "index.html"
    if not index_path.exists():
        raise HTTPException(404, detail="Preview not found")
    return FileResponse(index_path, media_type="text/html")


@router.get("/projects/{project_id}/{asset_name}")
async def get_project_root_file(
    project_id: str,
    asset_name: str,
    current_user: User = Depends(get_current_user_or_token_query),
):
    """Serve fallback image or other root files for the preview iframe."""
    meta = get_project_meta(project_id)
    if not meta:
        raise HTTPException(404, detail="Project not found")
    if meta.get("userId") != current_user.id:
        raise HTTPException(403, detail="Not authorized to access this project")
    project_path = get_project_path(project_id)
    if not project_path:
        raise HTTPException(404, detail="Project files not found")
        
    # Prevent directory traversal
    if ".." in asset_name or "/" in asset_name:
        raise HTTPException(400, detail="Invalid filename")
        
    asset_path = project_path / asset_name
    if not asset_path.exists():
        raise HTTPException(404, detail="File not found")
        
    media_type = "application/octet-stream"
    if asset_name.endswith(".png"): media_type = "image/png"
    elif asset_name.endswith(".jpg") or asset_name.endswith(".jpeg"): media_type = "image/jpeg"
        
    return FileResponse(asset_path, media_type=media_type)


@router.get("/projects/{project_id}/assets/{asset_name}")
async def get_project_asset(
    project_id: str,
    asset_name: str,
    current_user: User = Depends(get_current_user_or_token_query),
):
    """Serve assets (images, gsap) for the preview iframe."""
    meta = get_project_meta(project_id)
    if not meta:
        raise HTTPException(404, detail="Project not found")
    if meta.get("userId") != current_user.id:
        raise HTTPException(403, detail="Not authorized to access this project")
    project_path = get_project_path(project_id)
    if not project_path:
        raise HTTPException(404, detail="Project files not found")
        
    # Prevent directory traversal
    if ".." in asset_name or "/" in asset_name:
        raise HTTPException(400, detail="Invalid filename")
        
    asset_path = project_path / "assets" / asset_name
    if not asset_path.exists():
        raise HTTPException(404, detail="Asset not found")
        
    media_type = "application/octet-stream"
    if asset_name.endswith(".js"): media_type = "application/javascript"
    elif asset_name.endswith(".png"): media_type = "image/png"
    elif asset_name.endswith(".jpg") or asset_name.endswith(".jpeg"): media_type = "image/jpeg"
    elif asset_name.endswith(".svg"): media_type = "image/svg+xml"
        
    return FileResponse(asset_path, media_type=media_type)


@router.get("/projects/{project_id}/banner.zip")
async def download_banner(
    project_id: str,
    current_user: User = Depends(get_current_user_or_token_query),
):
    """Stream project as banner.zip. Only for project owner."""
    meta = get_project_meta(project_id)
    if not meta:
        raise HTTPException(404, detail="Project not found")
    if meta.get("userId") != current_user.id:
        raise HTTPException(403, detail="Not authorized to access this project")
    project_path = get_project_path(project_id)
    if not project_path:
        raise HTTPException(404, detail="Project files not found")

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in project_path.rglob("*"):
            if f.is_file():
                arcname = f.relative_to(project_path)
                
                # Exclude internal backend files from the final client ZIP
                # Google Ads rejects anything unnecessary
                if arcname.name in ["meta.json", "project.json", ".DS_Store"]:
                    continue
                if "assets/gsap.min.js" in str(arcname):
                    continue  # We use the CDN in the HTML now, no need for the local file in the zip
                    
                zf.write(f, arcname)
    buffer.seek(0)
    return StreamingResponse(
        buffer,
        media_type="application/zip",
        headers={"Content-Disposition": f"attachment; filename=banner_{project_id}.zip"},
    )
