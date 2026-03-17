# 🇮🇳 Smart Citizen Helpline (GovLine)

A complete, fully functional user-facing web portal for an AI-powered municipal issue reporting system. Built for speed, scale, and accessibility in the Indian context.

Previously purely an API backend, GovLine is now a **production-ready frontend application** served directly through **FastAPI and Jinja2 templates**, utilizing a robust JWT Authentication system and Dashboards.
# GovLine: Smart Citizen Helpline & Certification Portal

GovLine is an AI-powered, multi-service backend solution designed for local governments and municipalities (currently optimized for the Indian context).

It has evolved from a single-track complaint ingestion API into a **unified digital dashboard** where citizens can both **report civic issues** and **apply for official certificates** (Domicile, Income, Residence).

## Core Architecture

This project strictly utilizes a simple, rapid-deployment stack:
*   **Backend:** FastAPI (Python 3.10+) utilizing SQLite for zero-config persistence.
*   **Security:** JWT-based authentication layered with native `bcrypt` password hashing.
*   **Frontend:** Pure HTML/JS and Tailwind CSS (served natively via Jinja2 side-loading—no React overhead).
*   **Intelligence:** Rule-based AI routing fallback guarantees zero-downtime parsing of civic reports.

## Features

*   **Dual Workflows:**
    1.  **Issue Reporting:** Raise AI-guided tickets for road repairs, water leaks, and electricity faults.
    2.  **Digital Wallet:** Apply for state certificates and track your approval status digitally.
*   **Role-Based Access Control (RBAC):**
    *   **Citizens:** Register via phone, submit claims, and view personal dashboards.
    *   **Staff/Admin:** Global view over all requests, capable of patching statuses and issuing official remarks.
*   **Graceful Expiry:** Built-in safeguards instantly redirect users upon JWT token expiry, ensuring the UI never crashes silently.

---

## 🚀 How to Run the Web Application

### 1. Install System Requirements
Ensure you are using Python 3.9+ and install the entire suite.
```bash
pip install fastapi uvicorn sqlalchemy pydantic pyjwt bcrypt passlib jinja2 python-multipart
```

### 2. Boot the Server
```bash
uvicorn main:app --reload
```
Because we're using Jinja2 Templates, both the backend logic and frontend styling (`Tailwind CSS CDN`) are served natively on the same port.

### 3. Access the UI
Navigate to the application root to interact with the new webapp:
[http://127.0.0.1:8000/](http://127.0.0.1:8000/)

---

## 🗄️ Database Persistence

**File Location:** `./app.db` (SQLite, created automatically alongside `main.py`).

At every startup, GovLine:
1. Runs `create_all()` on all tables — **safe, never wipes existing data**.
2. Counts existing users. If the table is **empty**, it seeds a default admin account:
   - **Phone:** `9999999999` (stored as `+919999999999`)
   - **Password:** `admin123`
   - **Role:** `admin`

> After a fresh install (or `rm app.db`), you can log in immediately with the credentials above.

---

## 🔒 Mandatory Login (Login Wall)

**All pages require authentication.** Visiting any URL without a valid JWT token will automatically redirect to `/login`. The only public pages are `/login` and `/register`.

Backend enforcement: All API endpoints (except `/auth/login` and `/auth/register`) require a valid `Authorization: Bearer <token>` header and return `401 Unauthorized` otherwise.

---

## 📱 Indian Phone Number Validation

- Phone numbers must be **exactly 10 digits** starting with **6, 7, 8, or 9**
- Regex: `^[6-9][0-9]{9}$`
- Stored internally as `+91XXXXXXXXXX`
- Frontend displays a fixed `+91` prefix on both login and register forms
- Login automatically normalizes 10-digit input to `+91` format

---

## 🔐 Role-Based Access Control (RBAC)

| Role | Capabilities | Restrictions |
| :--- | :--- | :--- |
| **Citizen** | Submit Complaints, Apply Certificates, Track Self-Records, Provide Feedback | Cannot access global queues or update statuses. |
| **Staff** | View Complaint Queue, Update Complaint Statuses | Cannot submit complaints/certificates, change priorities, or access certificate management. |
| **Admin** | View All Complaints & Certificates, Change Priorities, Approve/Reject Certificates | Cannot submit complaints/certificates. |

> **Backend enforcement is independent of UI.** API-level role checks return `403 Forbidden` regardless of how the request is made.

---

## 💬 Citizen Feedback & Complaint Reopening

When a complaint is marked **"Resolved"** by Staff/Admin:
1. The citizen sees **"Are you satisfied?"** with **[Yes]** and **[No]** buttons.
2. If **Yes**: Feedback is recorded as `satisfied`.
3. If **No**: Citizen is prompted for an optional comment. Complaint status automatically changes to **"Reopened"** (shown in blue).

API: `POST /complaint/{id}/feedback` — Citizen only, only on resolved complaints.

---

### API Routes Reference

#### Authentication
*   `POST /auth/register`: Create a new user (validates Indian phone number).
*   `POST /auth/login`: Exchange credentials for a JWT.
*   `GET /auth/me`: Resolve current JWT to User properties.

#### Issue Reporting (Complaints)
*   `POST /complaint`: [Citizen Only] Submit an issue for AI ingestion.
*   `GET /complaints`: List complaints (Citizens see own; Staff/Admins see global).
*   `PATCH /complaint/{id}`: [Staff/Admin Only] Modify ticket status.
*   `PATCH /complaint/{id}/priority`: [Admin Only] Change ticket priority.
*   `POST /complaint/{id}/feedback`: [Citizen Only] Submit satisfaction feedback.

#### Certification Portal
*   `POST /certificate/apply`: [Citizen Only] Request a certificate.
*   `GET /certificate/my`: Retrieve the citizen's personal digital wallet.
*   `GET /certificate/all`: [Admin Only] Retrieve the global queue of certificate requests.
*   `PATCH /certificate/{id}/status`: [Admin Only] Approve/Reject certificates.

---

## 🧭 Example Usage Flow

**1. Create Accounts:**
1. Navigate to `/register`.
2. Enter a valid Indian mobile number (10 digits starting with 6-9).
3. Select your role and create the account.

**2. Submit as Citizen:**
1. Login with your Citizen credentials.
2. Click `Raise Complaint` in the Navigation Bar.
3. Describe your issue and submit.

**3. Triage as Admin:**
1. Login with Admin credentials (`9999999999` / `admin123`).
2. Navigate to `All Complaints`.
3. Update status or priority using the dropdown controls.

**4. Feedback Loop:**
1. After Admin marks a complaint "Resolved", the Citizen sees feedback buttons.
2. Clicking "No" reopens the complaint for further review.

