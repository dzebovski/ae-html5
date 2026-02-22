from typing import List, Optional, Union, Dict
from pydantic import BaseModel

class KeyframeData(BaseModel):
    time: float
    value: Union[float, List[float]]
    easeIn: Optional[Dict[str, float]] = None  # { "influence": float, "speed": float }
    easeOut: Optional[Dict[str, float]] = None

class PropertyData(BaseModel):
    animated: bool = False
    value: Union[float, List[float]]
    keyframes: Optional[List[KeyframeData]] = []

class TransformData(BaseModel):
    position: PropertyData
    scale: PropertyData
    rotation: PropertyData
    opacity: PropertyData

class LayerInput(BaseModel):
    name: str
    index: int
    type: str # 'text', 'image', 'visual', 'other'
    content: Optional[str] = None # For text layers
    filePath: Optional[str] = None # For image layers
    transform: TransformData

class AECompositionInput(BaseModel):
    name: str
    width: int
    height: int
    duration: float
    fps: float
    layers: List[LayerInput]
