from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import or_, select
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import researcher_or_admin
from app.models import Case, Patient, User
from app.utils.helpers import context, generate_case_number, log_activity, templates
from app.utils.security import csrf_token, validate_csrf

router=APIRouter(prefix="/cases",tags=["Cases"])

@router.get("")
def list_cases(request:Request,q:str="",page:int=1,db:Session=Depends(get_db),user:User=Depends(researcher_or_admin)):
    stmt=select(Case).where(Case.created_by==user.id)
    if q: stmt=stmt.where(or_(Case.case_number.contains(q),Case.case_title.contains(q)))
    items=db.scalars(stmt.order_by(Case.created_at.desc()).offset((max(page,1)-1)*15).limit(15)).all()
    return templates.TemplateResponse("cases/index.html",context(request,user=user,cases=items,q=q,page=page,csrf_token=csrf_token(request)))

@router.get("/create")
def create_page(request:Request,db:Session=Depends(get_db),user:User=Depends(researcher_or_admin)):
    patients=db.scalars(select(Patient).where(Patient.created_by==user.id).order_by(Patient.created_at.desc())).all()
    return templates.TemplateResponse("cases/create.html",context(request,user=user,patients=patients,case=None,csrf_token=csrf_token(request)))

@router.post("/create")
def create_case(request:Request,patient_id:str=Form(""),case_title:str=Form(...),clinical_note:str=Form(""),case_status:str=Form("Open"),csrf:str=Form(...),db:Session=Depends(get_db),user:User=Depends(researcher_or_admin)):
    validate_csrf(request,csrf); c=Case(case_number=generate_case_number(db),patient_id=int(patient_id) if patient_id else None,case_title=case_title.strip(),clinical_note=clinical_note.strip() or None,case_status=case_status if case_status in {"Open","Reviewed","Archived"} else "Open",created_by=user.id)
    db.add(c);db.commit();db.refresh(c);log_activity(db,user.id,"Case Created",f"Created case {c.case_number}",request.client.host if request.client else None)
    return RedirectResponse(f"/cases/{c.id}",status_code=303)

@router.get("/{case_id}")
def view_case(case_id:int,request:Request,db:Session=Depends(get_db),user:User=Depends(researcher_or_admin)):
    c=db.get(Case,case_id)
    if not c or (user.role!="admin" and c.created_by!=user.id): raise HTTPException(404,"Case not found")
    return templates.TemplateResponse("cases/view.html",context(request,user=user,case=c,csrf_token=csrf_token(request)))

@router.get("/{case_id}/edit")
def edit_page(case_id:int,request:Request,db:Session=Depends(get_db),user:User=Depends(researcher_or_admin)):
    c=db.get(Case,case_id)
    if not c or (user.role!="admin" and c.created_by!=user.id): raise HTTPException(404,"Case not found")
    patients=db.scalars(select(Patient).where(Patient.created_by==user.id)).all()
    return templates.TemplateResponse("cases/create.html",context(request,user=user,patients=patients,case=c,csrf_token=csrf_token(request)))

@router.post("/{case_id}/edit")
def edit_case(case_id:int,request:Request,patient_id:str=Form(""),case_title:str=Form(...),clinical_note:str=Form(""),case_status:str=Form("Open"),csrf:str=Form(...),db:Session=Depends(get_db),user:User=Depends(researcher_or_admin)):
    validate_csrf(request,csrf); c=db.get(Case,case_id)
    if not c or (user.role!="admin" and c.created_by!=user.id): raise HTTPException(404,"Case not found")
    c.patient_id=int(patient_id) if patient_id else None;c.case_title=case_title.strip();c.clinical_note=clinical_note.strip() or None;c.case_status=case_status if case_status in {"Open","Reviewed","Archived"} else "Open";db.commit()
    return RedirectResponse(f"/cases/{c.id}",status_code=303)
