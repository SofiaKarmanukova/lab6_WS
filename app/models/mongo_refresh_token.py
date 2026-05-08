from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class RefreshTokenDocument(BaseModel):
    """Модель Refresh Token для MongoDB"""
    id: Optional[str] = Field(None, alias="_id")
    user_id: str
    token_hash: str
    expires_at: datetime
    revoked: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True