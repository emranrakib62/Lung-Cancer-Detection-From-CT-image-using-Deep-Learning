import csv
from io import StringIO
from pathlib import Path
from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import RedirectResponse, Response
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.ai.model_loader import clear_model_cache
from app.config import settings
from app.database import get_db
from app.dependencies import admin_user
from app.models import ActivityLog, AIModel, Case, Patient, Prediction, Scan, User
from app.utils.helpers import context, log_activity, templates
from app.utils.security import csrf_token, validate_csrf

router=APIRouter(prefix="/admin",tags=["Admin"])

@router.get("")
def dashboard(request:Request,db:Session=Depends(get_db),user:User=Depends(admin_user)):
    counts={"researchers":db.scalar(select(func.count()).select_from(User).where(User.role=="researcher")) or 0,"patients":db.scalar(select(func.count()).select_from(Patient)) or 0,"cases":db.scalar(select(func.count()).select_from(Case)) or 0,"scans":db.scalar(select(func.count()).select_from(Scan)) or 0,"predictions":db.scalar(select(func.count()).select_from(Prediction)) or 0,"models":db.scalar(select(func.count()).select_from(AIModel).where(AIModel.status=="active")) or 0}
    recent_predictions=db.scalars(select(Prediction).order_by(Prediction.created_at.desc()).limit(10)).all();recent_activity=db.scalars(select(ActivityLog).order_by(ActivityLog.created_at.desc()).limit(10)).all()
    return templates.TemplateResponse("admin/dashboard.html",context(request,user=user,counts=counts,recent_predictions=recent_predictions,recent_activity=recent_activity,csrf_token=csrf_token(request)))

@router.get("/users")
def users(request:Request,q:str="",db:Session=Depends(get_db),user:User=Depends(admin_user)):
    stmt=select(User).where(User.role=="researcher")
    if q: stmt=stmt.where(User.email.contains(q)|User.name.contains(q))
    return templates.TemplateResponse("admin/users.html",context(request,user=user,users=db.scalars(stmt.order_by(User.created_at.desc())).all(),q=q,csrf_token=csrf_token(request)))

@router.post("/users/{user_id}/toggle")
def toggle_user(user_id:int,request:Request,csrf:str=Form(...),db:Session=Depends(get_db),user:User=Depends(admin_user)):
    validate_csrf(request,csrf);target=db.get(User,user_id)
    if not target or target.role!="researcher": raise HTTPException(404,"Researcher not found")
    target.status="inactive" if target.status=="active" else "active";db.commit();log_activity(db,user.id,"User Status Changed",f"Changed status for {target.email}",request.client.host if request.client else None)
    return RedirectResponse("/admin/users",status_code=303)

@router.get("/models")
def models(request:Request,db:Session=Depends(get_db),user:User=Depends(admin_user)):
    return templates.TemplateResponse("admin/models.html",context(request,user=user,models=db.scalars(select(AIModel).order_by(AIModel.model_category,AIModel.model_name)).all(),csrf_token=csrf_token(request)))

@router.post("/models/{model_id}/default")
def set_default(model_id:int,request:Request,csrf:str=Form(...),db:Session=Depends(get_db),user:User=Depends(admin_user)):
    validate_csrf(request,csrf);target=db.get(AIModel,model_id)
    if not target: raise HTTPException(404,"Model not found")
    for m in db.scalars(select(AIModel)).all(): m.is_default=(m.id==target.id)
    target.status="active";db.commit();clear_model_cache();log_activity(db,user.id,"Default Model Changed",f"Default model set to {target.model_code}",request.client.host if request.client else None)
    return RedirectResponse("/admin/models",status_code=303)

@router.post("/models/{model_id}/toggle")
def toggle_model(model_id:int,request:Request,csrf:str=Form(...),db:Session=Depends(get_db),user:User=Depends(admin_user)):
    validate_csrf(request,csrf);target=db.get(AIModel,model_id)
    if not target: raise HTTPException(404,"Model not found")
    target.status="inactive" if target.status=="active" else "active";target.is_default=False if target.status=="inactive" else target.is_default;db.commit();clear_model_cache(target.id)
    return RedirectResponse("/admin/models",status_code=303)

@router.post("/models/{model_id}/upload")
async def upload_model(model_id:int,request:Request,csrf:str=Form(...),model_file:UploadFile=File(...),db:Session=Depends(get_db),user:User=Depends(admin_user)):
    validate_csrf(request,csrf);target=db.get(AIModel,model_id)
    if not target: raise HTTPException(404,"Model not found")
    suffix=Path(model_file.filename or "").suffix.lower()
    if suffix not in {".keras",".h5"}: raise HTTPException(400,"Only .keras and .h5 files are allowed")
    data=await model_file.read()
    if len(data)>2*1024*1024*1024: raise HTTPException(400,"Model file is too large")
    root=Path(settings.model_directory);root.mkdir(parents=True,exist_ok=True);filename=f"{target.model_code.lower()}{suffix}";(root/filename).write_bytes(data);target.model_file=filename;db.commit();clear_model_cache(target.id)
    return RedirectResponse("/admin/models",status_code=303)

@router.get("/predictions")
def predictions(request:Request,db:Session=Depends(get_db),user:User=Depends(admin_user)):
    return templates.TemplateResponse("admin/predictions.html",context(request,user=user,predictions=db.scalars(select(Prediction).order_by(Prediction.created_at.desc()).limit(500)).all(),csrf_token=csrf_token(request)))

@router.get("/predictions.csv")
def export_predictions(db:Session=Depends(get_db),user:User=Depends(admin_user)):
    output=StringIO();w=csv.writer(output);w.writerow(["prediction_id","case_number","model","predicted_class","confidence","review_status","created_at"])
    for p in db.scalars(select(Prediction).order_by(Prediction.created_at.desc())).all(): w.writerow([p.id,p.scan.case.case_number,p.ai_model.model_code if p.ai_model else "",p.predicted_class,p.confidence_score,p.review_status,p.created_at.isoformat()])
    return Response(output.getvalue(),media_type="text/csv",headers={"Content-Disposition":'attachment; filename="predictions.csv"'})

@router.get("/activity-logs")
def activity_logs(request:Request,db:Session=Depends(get_db),user:User=Depends(admin_user)):
    return templates.TemplateResponse("admin/activity_logs.html",context(request,user=user,logs=db.scalars(select(ActivityLog).order_by(ActivityLog.created_at.desc()).limit(500)).all()))
