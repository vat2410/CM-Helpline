from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

# ---- Token Schemas ----
class Token(BaseModel):
    access_token: str
    token_type: str
    role: str

# ---- User Schemas ----
class UserCreate(BaseModel):
    name: str
    phone: str
    password: str
    email: Optional[EmailStr] = None
    role: str = "citizen"

class UserResponse(BaseModel):
    id: str
    name: str
    phone: str
    email: Optional[EmailStr] = None
    role: str

    class Config:
        from_attributes = True

# ---- Complaint Schemas ----
class ComplaintCreate(BaseModel):
    description: str

class ComplaintResponse(BaseModel):
    id: str
    user_id: str
    description: str
    category: str
    priority: str
    confidence_score: float
    status: str
    assigned_to: str | None = None
    feedback_status: Optional[str] = None
    feedback_comment: Optional[str] = None
    is_legitimate: bool = True
    spam_score: float = 0.0
    created_at: datetime
    updated_at: datetime
    
    # Nesting limited user context dynamically if joined
    user: Optional[UserResponse] = None

class ComplaintUpdate(BaseModel):
    status: str
    
    class Config:
        from_attributes = True

class FeedbackCreate(BaseModel):
    feedback_status: str # satisfied / not satisfied
    comment: Optional[str] = None

# ---- Certificate Schemas ----
class CertificateCreate(BaseModel):
    type: str
    details: str

class CertificateResponse(BaseModel):
    id: str
    user_id: str
    type: str
    details: str
    status: str
    admin_remark: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    user: Optional[UserResponse] = None

class CertificateUpdate(BaseModel):
    status: str
    admin_remark: Optional[str] = None
    
    class Config:
        from_attributes = True

class PriorityUpdate(BaseModel):
    priority: str  # high, normal, or low
