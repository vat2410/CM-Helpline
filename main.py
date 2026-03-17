from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.templating import Jinja2Templates
from contextlib import asynccontextmanager
from models.database import engine, Base, SessionLocal
from routes.complaints import router as complaints_router
from routes.auth import router as auth_router
from routes.certificates import router as certificates_router
from models.models import UserDB
from auth.security import get_password_hash
import os

# ─── Lifespan (Startup/Shutdown) ────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Ensure all tables exist (safe – won't drop existing data)
    Base.metadata.create_all(bind=engine)
    print("[GOVLINE] ✅ Database tables verified.")

    db_path = os.path.abspath("app.db")
    print(f"[GOVLINE] 📁 Database file: {db_path}")

    # 2. Seed a fallback test user if the users table is empty
    db = SessionLocal()
    try:
        user_count = db.query(UserDB).count()
        print(f"[GOVLINE] 👥 Users currently in DB: {user_count}")

        if user_count == 0:
            print("[GOVLINE] 🌱 No users found. Seeding default admin account...")
            seed_user = UserDB(
                name="GovLine Admin",
                phone="+919999999999",
                email="admin@govline.in",
                hashed_password=get_password_hash("admin123"),
                role="admin"
            )
            db.add(seed_user)
            db.commit()
            print("[GOVLINE] ✅ Default admin created → Phone: 9999999999 / Password: admin123")
        else:
            print("[GOVLINE] ✅ Existing user data intact. Skipping seed.")
    finally:
        db.close()

    print("[GOVLINE] 🚀 Server ready at http://127.0.0.1:8000/")
    yield
    print("[GOVLINE] 🛑 Server shutting down.")


app = FastAPI(title="Smart Citizen Helpline", lifespan=lifespan)

templates = Jinja2Templates(directory="templates")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict to frontend deploy URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(auth_router)
app.include_router(complaints_router)
app.include_router(certificates_router)

@app.get("/", response_class=HTMLResponse)
def read_root(request: Request):
    """
    Render main landing page for Citizen Helpline.
    """
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/submit", response_class=HTMLResponse)
def get_submit_page(request: Request):
    """
    Render complaint submission interface.
    """
    return templates.TemplateResponse("submit.html", {"request": request})

@app.get("/track", response_class=HTMLResponse)
def get_track_page(request: Request):
    return templates.TemplateResponse("track.html", {"request": request})

@app.get("/login", response_class=HTMLResponse)
def get_login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/register", response_class=HTMLResponse)
def get_register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

@app.get("/dashboard", response_class=HTMLResponse)
def get_dashboard_page(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})

@app.get("/apply-certificate", response_class=HTMLResponse)
def get_apply_cert_page(request: Request):
    return templates.TemplateResponse("apply_certificate.html", {"request": request})

@app.get("/certificates", response_class=HTMLResponse)
def get_certificates_page(request: Request):
    return templates.TemplateResponse("certificates.html", {"request": request})

@app.get("/health")
def health_check():
    """
    Simple health check endpoint for systems to verify API status.
    """
    return {"status": "healthy", "version": "1.0.0", "system": "govline"}
