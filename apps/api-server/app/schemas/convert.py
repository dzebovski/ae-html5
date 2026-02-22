from pydantic import BaseModel


class ConvertResponse(BaseModel):
    projectId: str
    previewUrl: str
