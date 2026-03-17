from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import uuid
from models.database import get_db
from models.models import CertificateDB, UserDB
from models.schemas import CertificateCreate, CertificateResponse, CertificateUpdate
from auth.security import get_current_user

router = APIRouter()

@router.post("/certificate/apply", response_model=CertificateResponse, status_code=201)
def apply_certificate(cert_in: CertificateCreate, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    """
    Citizen-only: Apply for a new certificate.
    """
    if current_user.role != "citizen":
        raise HTTPException(status_code=403, detail="Only citizens can apply for certificates.")

    allowed_types = ["Domicile", "Income", "Residence"]
    if cert_in.type not in allowed_types:
        raise HTTPException(status_code=400, detail="Invalid certificate type.")

    new_cert = CertificateDB(
        id=str(uuid.uuid4()),
        user_id=current_user.id,
        type=cert_in.type,
        details=cert_in.details,
        status="Pending"
    )
    
    db.add(new_cert)
    db.commit()
    db.refresh(new_cert)
    return new_cert

@router.get("/certificate/my", response_model=list[CertificateResponse])
def get_my_certificates(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    """
    Get all certificates belonging to the currently logged in user.
    """
    return db.query(CertificateDB).filter(CertificateDB.user_id == current_user.id).order_by(CertificateDB.created_at.desc()).offset(skip).limit(limit).all()

@router.get("/certificate/all", response_model=list[CertificateResponse])
def get_all_certificates(status: str = None, skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    """
    Admin only: View all certificate requests across the system.
    """
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can view all certificate requests.")
        
    query = db.query(CertificateDB).order_by(CertificateDB.created_at.desc())
    if status:
        query = query.filter(CertificateDB.status.ilike(f"%{status}%"))
        
    return query.offset(skip).limit(limit).all()

@router.patch("/certificate/{cert_id}/status", response_model=CertificateResponse)
def update_certificate_status(cert_id: str, patch_data: CertificateUpdate, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    """
    Admin only: Approve or Reject a certificate request and add remarks.
    """
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can approve/reject certificates.")
        
    cert = db.query(CertificateDB).filter(CertificateDB.id == cert_id).first()
    if not cert:
        raise HTTPException(status_code=404, detail="Certificate not found")
        
    if patch_data.status not in ["Pending", "Approved", "Rejected"]:
        raise HTTPException(status_code=400, detail="Invalid status update.")
        
    cert.status = patch_data.status
    if patch_data.admin_remark is not None:
        cert.admin_remark = patch_data.admin_remark
        
    db.commit()
    db.refresh(cert)
    return cert
