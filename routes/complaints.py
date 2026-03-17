from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import uuid
from models.database import get_db
from models.models import ComplaintDB, UserDB
from models.schemas import ComplaintCreate, ComplaintResponse, ComplaintUpdate, PriorityUpdate, FeedbackCreate
from services.ai_service import classify_complaint
from auth.security import get_current_user

router = APIRouter()

@router.post("/complaint", response_model=ComplaintResponse, status_code=201)
def submit_complaint(complaint: ComplaintCreate, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    """
    Citizen-only: Ingest a new complaint, classify via AI, and store it.
    """
    if current_user.role != "citizen":
        raise HTTPException(status_code=403, detail="Only citizens can submit complaints.")
    # 1. AI Classification
    ai_result = classify_complaint(complaint.description)
    
    # Auto-assign logic based on Category
    department_map = {
        "Road": "Dept of Public Works",
        "Water": "Water & Sanitation Dept",
        "Electricity": "Electrical Grid Authority",
        "Garbage": "Waste Management Services",
        "Emergency": "Central Emergency Command",
        "Other": "General Support Pool"
    }
    assigned_department = department_map.get(ai_result["category"], "General Support Pool")
    
    # 2. Database Insertion
    db_complaint = ComplaintDB(
        id=str(uuid.uuid4()),
        user_id=current_user.id,
        description=complaint.description,
        category=ai_result["category"],
        priority=ai_result["priority"],
        confidence_score=ai_result["confidence_score"],
        status="Pending",
        assigned_to=assigned_department
    )
    
    db.add(db_complaint)
    db.commit()
    db.refresh(db_complaint)
    
    return db_complaint

@router.get("/complaints", response_model=list[ComplaintResponse])
def list_complaints(
    skip: int = 0, 
    limit: int = 100, 
    status: str = None, 
    category: str = None, 
    db: Session = Depends(get_db), 
    current_user: UserDB = Depends(get_current_user)
):
    """
    Retrieve complaints (Role Based: Citizens see own, Staff/Admins see all assigned/global).
    Supports filtering by status and category for admins/staff.
    """
    query = db.query(ComplaintDB).order_by(ComplaintDB.created_at.desc())
    
    if current_user.role == "citizen":
        query = query.filter(ComplaintDB.user_id == current_user.id)
    
    if status and current_user.role in ["staff", "admin"]:
        query = query.filter(ComplaintDB.status.ilike(f"%{status}%"))
    if category and current_user.role in ["staff", "admin"]:
        query = query.filter(ComplaintDB.category.ilike(f"%{category}%"))
        
    complaints = query.offset(skip).limit(limit).all()
    return complaints

@router.get("/api/complaints/{complaint_id}", response_model=ComplaintResponse)
def get_complaint_by_id(complaint_id: str, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    """
    Authenticated tracking endpoint to fetch specific complaint status.
    """
    db_complaint = db.query(ComplaintDB).filter(ComplaintDB.id == complaint_id).first()
    if not db_complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return db_complaint

@router.patch("/complaint/{complaint_id}", response_model=ComplaintResponse)
def update_complaint_status(complaint_id: str, update_data: ComplaintUpdate, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    """
    Staff / Admin: Update the status of a complaint.
    """
    if current_user.role not in ["staff", "admin"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update status")
        
    db_complaint = db.query(ComplaintDB).filter(ComplaintDB.id == complaint_id).first()
    if not db_complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
        
    db_complaint.status = update_data.status
    # Reset feedback fields when status changes (admin/staff re-processing)
    db_complaint.feedback_status = None
    db_complaint.feedback_comment = None
    db.commit()
    db.refresh(db_complaint)
    return db_complaint

@router.patch("/complaint/{complaint_id}/priority", response_model=ComplaintResponse)
def update_complaint_priority(complaint_id: str, update_data: PriorityUpdate, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    """
    Admin-only: Change the priority level of a complaint.
    """
    if current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only admins can change complaint priority.")

    valid_priorities = ["high", "normal", "low"]
    if update_data.priority.lower() not in valid_priorities:
        raise HTTPException(status_code=400, detail=f"Invalid priority. Choose from: {valid_priorities}")

    db_complaint = db.query(ComplaintDB).filter(ComplaintDB.id == complaint_id).first()
    if not db_complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")

    db_complaint.priority = update_data.priority.lower()
    db.commit()
    db.refresh(db_complaint)
    return db_complaint

@router.post("/complaint/{complaint_id}/feedback", response_model=ComplaintResponse)
def submit_feedback(complaint_id: str, feedback: FeedbackCreate, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    """
    Citizen-only: Provide feedback after complaint is resolved.
    If 'not satisfied', complaint is automatically reopened.
    """
    if current_user.role != "citizen":
        raise HTTPException(status_code=403, detail="Only citizens can provide feedback.")

    db_complaint = db.query(ComplaintDB).filter(ComplaintDB.id == complaint_id).first()
    if not db_complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")

    if db_complaint.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can only provide feedback on your own complaints.")

    if db_complaint.status.lower() != "resolved":
        raise HTTPException(status_code=400, detail="Feedback can only be given on resolved complaints.")

    valid_statuses = ["satisfied", "not satisfied"]
    if feedback.feedback_status.lower() not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid feedback. Choose from: {valid_statuses}")

    db_complaint.feedback_status = feedback.feedback_status.lower()
    db_complaint.feedback_comment = feedback.comment

    # Auto-reopen if not satisfied
    if feedback.feedback_status.lower() == "not satisfied":
        db_complaint.status = "Reopened"

    db.commit()
    db.refresh(db_complaint)
    return db_complaint

