from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.utils.helpers import context, log_activity, templates
from app.utils.security import clear_login_attempts, csrf_token, enforce_login_rate_limit, hash_password, validate_csrf, verify_password

router = APIRouter(tags=["Authentication"])

@router.get("/")
def root(request: Request):
    return RedirectResponse("/dashboard" if request.session.get("user_id") else "/login", status_code=303)

@router.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse("auth/login.html", context(request, csrf_token=csrf_token(request), error=None))

@router.post("/login")
def login(request: Request, email: str = Form(...), password: str = Form(...), csrf: str = Form(...), remember_me: str | None = Form(None), db: Session = Depends(get_db)):
    validate_csrf(request, csrf)
    key = f"{request.client.host if request.client else 'unknown'}:{email.lower().strip()}"; enforce_login_rate_limit(key)
    user = db.scalar(select(User).where(User.email == email.lower().strip()))
    if not user or user.status != "active" or not verify_password(password, user.password_hash):
        return templates.TemplateResponse("auth/login.html", context(request, csrf_token=csrf_token(request), error="Invalid email or password."), status_code=400)
    clear_login_attempts(key); request.session["user_id"] = user.id; request.session["role"] = user.role; request.session["remember_me"] = bool(remember_me)
    log_activity(db, user.id, "Login", "User signed in", request.client.host if request.client else None)
    return RedirectResponse("/admin" if user.role == "admin" else "/dashboard", status_code=303)

@router.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse("auth/register.html", context(request, csrf_token=csrf_token(request), error=None))

@router.post("/register")
def register(request: Request, name: str = Form(...), email: str = Form(...), phone: str = Form(""), organization: str = Form(""), password: str = Form(...), confirm_password: str = Form(...), csrf: str = Form(...), db: Session = Depends(get_db)):
    validate_csrf(request, csrf); email = email.lower().strip()
    error = None
    if len(password) < 8: error = "Password must be at least 8 characters."
    elif password != confirm_password: error = "Passwords do not match."
    elif db.scalar(select(User).where(User.email == email)): error = "An account with this email already exists."
    if error: return templates.TemplateResponse("auth/register.html", context(request, csrf_token=csrf_token(request), error=error), status_code=400)
    user = User(name=name.strip(), email=email, phone=phone.strip() or None, organization=organization.strip() or None, password_hash=hash_password(password), role="researcher", status="active")
    db.add(user); db.commit(); db.refresh(user); request.session["user_id"] = user.id; request.session["role"] = user.role
    log_activity(db, user.id, "Registration", "Researcher account created", request.client.host if request.client else None)
    return RedirectResponse("/dashboard", status_code=303)

@router.post("/logout")
def logout(request: Request, csrf: str = Form(...), db: Session = Depends(get_db)):
    validate_csrf(request, csrf); user_id = request.session.get("user_id")
    if user_id: log_activity(db, int(user_id), "Logout", "User signed out", request.client.host if request.client else None)
    request.session.clear(); return RedirectResponse("/login", status_code=303)
