from pydantic import BaseModel
from typing import Generic, TypeVar, Optional

T = TypeVar("T")

class Meta(BaseModel):
    source:    str = "frankfurter.dev"
    cached_at: Optional[str] = None

class ApiResponse(BaseModel, Generic[T]):
    success: bool = True
    data:    T
    meta:    Meta = Meta()