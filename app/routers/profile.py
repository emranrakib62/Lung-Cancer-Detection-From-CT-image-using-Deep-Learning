from fastapi import APIRouter, Depends, Form, Request
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import researcher_or_admin
from app.models import User
from app.utils.helpers import context, templates
from app.utils.security import csrf_token, hash_password, validate_csrf, verify_password

router=APIRouter(prefix="/profile",tags=["Profile"])

@router.get("")
def profile(request:Request,user:User=Depends(researcher_or_admin)):
    return templates.TemplateResponse("profile/index.html",context(request,user=user,csrf_token=csrf_token(request),message=None))

@router.post("")
def update(request:Request,name:str=Form(...),phone:str=Form(""),organization:str=Form(""),current_password:str=Form(""),new_password:str=Form(""),csrf:str=Form(...),db:Session=Depends(get_db),user:User=Depends(researcher_or_admin)):
    validate_csrf(request,csrf);user.name=name.strip();user.phone=phone.strip() or None;user.organization=organization.strip() or None;message="Profile updated."
    if new_password:
        if not verify_password(current_password,user.password_hash): return templates.TemplateResponse("profile/index.html",context(request,user=user,csrf_token=csrf_token(request),message="Current password is incorrect."),status_code=400)
        if len(new_password)<8: return templates.TemplateResponse("profile/index.html",context(request,user=user,csrf_token=csrf_token(request),message="New password must be at least 8 characters."),status_code=400)
        user.password_hash=hash_password(new_password);message="Profile and password updated."
    db.commit();return templates.TemplateResponse("profile/index.html",context(request,user=user,csrf_token=csrf_token(request),message=message))
