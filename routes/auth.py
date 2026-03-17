from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
import re
from models.database import get_db
from models.models import UserDB
from models.schemas import UserCreate, UserResponse, Token
from auth.security import get_password_hash, verify_password, create_access_token, get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

INDIAN_PHONE_REGEX = re.compile(r"^[6-9][0-9]{9}$")

@router.post("/register", response_model=UserResponse, status_code=201)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    # Validate Indian mobile number
    raw_phone = user_in.phone.replace("+91", "").strip()
    if not INDIAN_PHONE_REGEX.match(raw_phone):
        raise HTTPException(status_code=400, detail="Invalid phone number. Must be 10 digits starting with 6-9.")

    stored_phone = f"+91{raw_phone}"
    print(f"DEBUG: Registering user - Phone: {stored_phone}, Role: {user_in.role}")

    if db.query(UserDB).filter(UserDB.phone == stored_phone).first():
        raise HTTPException(status_code=400, detail="Phone number already registered")

    if user_in.email and db.query(UserDB).filter(UserDB.email == user_in.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = UserDB(
        name=user_in.name,
        phone=stored_phone,
        email=user_in.email,
        hashed_password=get_password_hash(user_in.password),
        role=user_in.role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # Normalize phone: if user enters 10 digits, prefix with +91
    phone_input = form_data.username.strip()
    if INDIAN_PHONE_REGEX.match(phone_input):
        phone_input = f"+91{phone_input}"

    print(f"DEBUG: Login attempt for Phone: {phone_input}")
    user = db.query(UserDB).filter(UserDB.phone == phone_input).first()

    if user:
        print("DEBUG: User found in DB. Verifying password...")
    else:
        print("DEBUG: User not found in DB.")

    if not user or not verify_password(form_data.password, user.hashed_password):
        print("DEBUG: Login failed. Incorrect phone number or password.")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect phone number or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": user.id, "role": user.role})
    return {"access_token": access_token, "token_type": "bearer", "role": user.role}

@router.get("/me", response_model=UserResponse)
def get_me(current_user: UserDB = Depends(get_current_user)):
    return current_user

