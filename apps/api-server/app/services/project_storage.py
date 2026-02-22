"""
File-based project storage. Saves under storage/projects/{project_id}/.
"""
import json
import shutil
import zipfile
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import BinaryIO

from app.core.config import settings
from app.schemas.ae_export import AECompositionInput


def _projects_dir() -> Path:
    path = Path(settings.STORAGE_PATH) / "projects"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _project_dir(project_id: str) -> Path:
    return _projects_dir() / project_id


def create_project_from_zip(zip_file: BinaryIO, user_id: str) -> tuple[str, Path]:
    """
    Extract zip, validate JSON, save project. Returns (project_id, project_dir).
    Zip must contain one .json (composition) and optionally image files.
    """
    project_id = str(uuid.uuid4())
    project_path = _project_dir(project_id)
    project_path.mkdir(parents=True, exist_ok=True)
    assets_path = project_path / "assets"
    assets_path.mkdir(exist_ok=True)

    comp_data = None
    with zipfile.ZipFile(zip_file, "r") as zf:
        for name in zf.namelist():
            if name.endswith("/"):
                continue
            if name.endswith(".json"):
                with zf.open(name) as f:
                    raw = json.load(f)
                    comp_data = AECompositionInput.model_validate(raw)
                    with open(project_path / "project.json", "w", encoding="utf-8") as out:
                        json.dump(raw, out, ensure_ascii=False, indent=2)
                    break
        if comp_data is None:
            raise ValueError("ZIP must contain a .json file (composition data)")

        # Extract assets (images) into assets/
        for name in zf.namelist():
            if name.endswith("/"):
                continue
            if not name.endswith(".json"):
                base = Path(name).name
                target = assets_path / base
                with zf.open(name) as src:
                    with open(target, "wb") as dst:
                        shutil.copyfileobj(src, dst)
                        
                # Basic Image Optimization for PNG and JPG
                try:
                    from PIL import Image
                    if target.suffix.lower() in [".png", ".jpg", ".jpeg"]:
                        with Image.open(target) as img:
                            if target.suffix.lower() == ".png":
                                # Optimize PNG (palette mode can save a lot of space)
                                # For simple banners, P mode is usually fine.
                                # To avoid degrading complex images too much, we just use save optimize=True.
                                # If needed later, we can add: img = img.convert("P", palette=Image.ADAPTIVE, colors=256)
                                img.save(target, format="PNG", optimize=True)
                            else:
                                img.save(target, format="JPEG", quality=85, optimize=True)
                except Exception as e:
                    print(f"Failed to optimize {target.name}: {e}")

    # Generate minimal index.html
    from app.services.generators.gsap_generator import generate_index_html
    html = generate_index_html(comp_data)
    with open(project_path / "index.html", "w", encoding="utf-8") as f:
        f.write(html)
        
    # Generate Fallback Image (using Pillow to create a solid color image with dimensions)
    try:
        from PIL import Image, ImageDraw
        w, h = comp_data.width, comp_data.height
        img = Image.new('RGB', (w, h), color=(50, 50, 50))
        d = ImageDraw.Draw(img)
        d.text((10, h/2 - 10), f"Fallback: {comp_data.name}", fill=(255, 255, 255))
        img.save(project_path / "fallback.jpg", quality=85)
    except Exception as e:
        print(f"Failed to generate fallback image: {e}")

    # Calculate actual size of the files that will be in the ZIP
    total_size_bytes = 0
    for file_path in project_path.rglob("*"):
        if file_path.is_file():
            # Exclude backend files that don't go into the ZIP
            if file_path.name in ["meta.json", "project.json", ".DS_Store"]:
                continue
            total_size_bytes += file_path.stat().st_size
    total_size_kb = round(total_size_bytes / 1024, 2)

    # Meta for project (owner, created)
    meta = {
        "userId": user_id,
        "name": comp_data.name,
        "width": comp_data.width,
        "height": comp_data.height,
        "sizeKb": total_size_kb,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    with open(project_path / "meta.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False)

    return project_id, project_path


def get_project_meta(project_id: str) -> dict | None:
    """Return meta.json content or None if project does not exist."""
    meta_path = _project_dir(project_id) / "meta.json"
    if not meta_path.exists():
        return None
    with open(meta_path, encoding="utf-8") as f:
        return json.load(f)


def get_project_path(project_id: str) -> Path | None:
    p = _project_dir(project_id)
    return p if p.exists() else None


def list_projects_for_user(user_id: str) -> list[dict]:
    """List projects owned by user. Returns list of { id, name, previewUrl, createdAt }."""
    projects = []
    base = _projects_dir()
    if not base.exists():
        return projects
    for path in base.iterdir():
        if not path.is_dir():
            continue
        meta_path = path / "meta.json"
        if not meta_path.exists():
            continue
        with open(meta_path, encoding="utf-8") as f:
            meta = json.load(f)
        if meta.get("userId") != user_id:
            continue
        projects.append({
            "id": path.name,
            "name": meta.get("name", "Untitled"),
            "previewUrl": f"{settings.PREVIEW_BASE_URL}/project/{path.name}",
            "createdAt": meta.get("createdAt") or "",
        })
    projects.sort(key=lambda p: p["createdAt"], reverse=True)
    return projects
