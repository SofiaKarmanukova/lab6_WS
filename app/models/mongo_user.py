from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class UserDocument(BaseModel):
    """Модель пользователя для MongoDB"""
    id: Optional[str] = Field(None, alias="_id")
    email: str
    password_hash: Optional[str] = None
    yandex_id: Optional[str] = None
    vk_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    deleted_at: Optional[datetime] = None
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }