from pydantic import BaseModel, EmailStr, Field, validator

class RegisterRequest(BaseModel):
    email: EmailStr = Field(..., example="user@example.com")
    password: str = Field(..., min_length=8, example="12345678")
    
    @validator('password')
    def password_min_length(cls, v):
        if len(v) < 8:
            raise ValueError('Пароль должен быть не менее 8 символов')
        return v

class LoginRequest(BaseModel):
    email: EmailStr = Field(..., example="user@example.com")
    password: str = Field(..., example="12345678")

class UserResponse(BaseModel):
    id: str  
    email: EmailStr

class MessageResponse(BaseModel):
    message: str

class WhoamiResponse(BaseModel):
    user: UserResponse