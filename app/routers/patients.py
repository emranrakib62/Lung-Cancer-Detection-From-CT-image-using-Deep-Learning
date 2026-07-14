from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import or_, select
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import researcher_or_admin
from app.models import Patient, User
from app.utils.helpers import context, generate_patient_code, log_activity, templates
from app.utils.security import csrf_token, validate_csrf

router = APIRouter(prefix="/patients", tags=["Patients"])

@router.get("")
def list_patients(request: Request, q: str = "", page: int = 1, db: Session = Depends(get_db), user: User = Depends(researcher_or_admin)):
    stmt = select(Patient).where(Patient.created_by==user.id)
    if q: stmt = stmt.where(or_(Patient.patient_code.contains(q), Patient.full_name.contains(q)))
    items = db.scalars(stmt.order_by(Patient.created_at.desc()).offset((max(page,1)-1)*15).limit(15)).all()
    return templates.TemplateResponse("patients/index.html", context(request,user=user,patients=items,q=q,page=page,csrf_token=csrf_token(request)))

@router.get("/create")
def create_page(request: Request, user: User = Depends(researcher_or_admin)):
    return templates.TemplateResponse("patients/create.html", context(request,user=user,csrf_token=csrf_token(request)))

@router.post("/create")
def create_patient(request: Request, full_name: str = Form(""), age: str = Form(""), gender: str = Form(""), phone: str = Form(""), clinical_note: str = Form(""), anonymous: str | None = Form(None), csrf: str = Form(...), db: Session = Depends(get_db), user: User = Depends(researcher_or_admin)):
    validate_csrf(request, csrf)
    p = Patient(patient_code=generate_patient_code(db), full_name=None if anonymous else full_name.strip() or None, age=int(age) if age.strip() else None, gender=gender.strip() or None, phone=None if anonymous else phone.strip() or None, clinical_note=clinical_note.strip() or None, created_by=user.id)
    db.add(p); db.commit(); db.refresh(p); log_activity(db,user.id,"Patient Created",f"Created patient {p.patient_code}",request.client.host if request.client else None)
    return RedirectResponse(f"/patients/{p.id}", status_code=303)

@router.get("/{patient_id}")
def view_patient(patient_id:int, request:Request, db:Session=Depends(get_db), user:User=Depends(researcher_or_admin)):
    p=db.get(Patient,patient_id)
    if not p or (user.role!="admin" and p.created_by!=user.id): raise HTTPException(404,"Patient not found")
    return templates.TemplateResponse("patients/view.html", context(request,user=user,patient=p,csrf_token=csrf_token(request)))

@router.get("/{patient_id}/edit")
def edit_page(patient_id:int, request:Request, db:Session=Depends(get_db), user:User=Depends(researcher_or_admin)):
    p=db.get(Patient,patient_id)
    if not p or (user.role!="admin" and p.created_by!=user.id): raise HTTPException(404,"Patient not found")
    return templates.TemplateResponse("patients/edit.html", context(request,user=user,patient=p,csrf_token=csrf_token(request)))

@router.post("/{patient_id}/edit")
def edit_patient(patient_id:int,request:Request,full_name:str=Form(""),age:str=Form(""),gender:str=Form(""),phone:str=Form(""),clinical_note:str=Form(""),csrf:str=Form(...),db:Session=Depends(get_db),user:User=Depends(researcher_or_admin)):
    validate_csrf(request,csrf); p=db.get(Patient,patient_id)
    if not p or (user.role!="admin" and p.created_by!=user.id): raise HTTPException(404,"Patient not found")
    p.full_name=full_name.strip() or None; p.age=int(age) if age.strip() else None; p.gender=gender.strip() or None; p.phone=phone.strip() or None; p.clinical_note=clinical_note.strip() or None
    db.commit(); log_activity(db,user.id,"Patient Updated",f"Updated patient {p.patient_code}",request.client.host if request.client else None)
    return RedirectResponse(f"/patients/{p.id}",status_code=303)
