from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from models.database import Base

class UserDB(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    phone = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True, nullable=True)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="citizen") # citizen, staff, admin
    
    complaints = relationship("ComplaintDB", back_populates="user")
    certificates = relationship("CertificateDB", back_populates="user")

class ComplaintDB(Base):
    __tablename__ = "complaints"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    description = Column(String, nullable=False)
    category = Column(String)
    priority = Column(String)
    confidence_score = Column(Float)
    status = Column(String, default="Pending")
    assigned_to = Column(String, nullable=True)
    feedback_status = Column(String, nullable=True) # e.g. satisfied, not satisfied
    feedback_comment = Column(String, nullable=True)
    is_legitimate = Column(Boolean, default=True)
    spam_score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("UserDB", back_populates="complaints")

class CertificateDB(Base):
    __tablename__ = "certificates"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    type = Column(String, nullable=False) # e.g. Domicile, Income, Residence
    details = Column(String, nullable=False) # JSON string or plain text block
    status = Column(String, default="Pending") # Pending, Approved, Rejected
    admin_remark = Column(String, nullable=True) # Official remarks upon action
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("UserDB", back_populates="certificates")
