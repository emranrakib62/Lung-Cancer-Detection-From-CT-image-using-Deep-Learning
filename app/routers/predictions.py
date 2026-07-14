from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from sqlalchemy import and_, select
from sqlalchemy.orm import Session
from app.ai.model_loader import ModelConfigurationError
from app.ai.model_registry import get_default_model, get_model_by_code
from app.ai.predictor import InvalidModelOutput, predict
from app.database import get_db
from app.dependencies import researcher_or_admin
from app.models import AIModel, Case, Prediction, Scan, User
from app.utils.file_handler import delete_file, save_upload
from app.utils.helpers import context, log_activity, templates
from app.utils.security import csrf_token, validate_csrf

router=APIRouter(prefix="/predictions",tags=["Predictions"])

def authorized(db,user,prediction_id):
    p=db.get(Prediction,prediction_id)
    if not p: raise HTTPException(404,"Prediction not found")
    if user.role!="admin" and p.predicted_by!=user.id: raise HTTPException(403,"Access denied")
    return p

@router.get("/upload")
def upload_page(request:Request,case_id:int|None=None,db:Session=Depends(get_db),user:User=Depends(researcher_or_admin)):
    cases=db.scalars(select(Case).where(Case.created_by==user.id,Case.case_status!="Archived").order_by(Case.created_at.desc())).all()
    models=db.scalars(select(AIModel).where(AIModel.status=="active").order_by(AIModel.is_default.desc(),AIModel.test_accuracy.desc())).all()
    return templates.TemplateResponse("predictions/upload.html",context(request,user=user,cases=cases,models=models,selected_case_id=case_id,csrf_token=csrf_token(request)))

@router.post("/analyze")
async def analyze(request:Request,case_id:int=Form(...),model_code:str=Form(""),csrf:str=Form(...),ct_image:UploadFile=File(...),db:Session=Depends(get_db),user:User=Depends(researcher_or_admin)):
    validate_csrf(request,csrf); case=db.get(Case,case_id)
    if not case or (user.role!="admin" and case.created_by!=user.id): raise HTTPException(404,"Case not found")
    ai_model=get_model_by_code(db,model_code) if model_code else get_default_model(db)
    if not ai_model: return JSONResponse({"ok":False,"message":"AI model file is not configured. Please contact the system administrator."},status_code=503)
    saved=None;scan=None
    try:
        saved=await save_upload(ct_image); scan=Scan(case_id=case.id,uploaded_by=user.id,**saved);db.add(scan);db.commit();db.refresh(scan)
        result=predict(scan.file_path,ai_model)
        p=Prediction(scan_id=scan.id,ai_model_id=ai_model.id,predicted_by=user.id,review_status="Not Reviewed",**result);db.add(p);db.commit();db.refresh(p)
        log_activity(db,user.id,"Prediction Generated",f"Prediction {p.id}: {p.predicted_class}",request.client.host if request.client else None)
        return JSONResponse({"ok":True,"redirect_url":f"/predictions/{p.id}"})
    except (ValueError,ModelConfigurationError,InvalidModelOutput) as exc:
        if scan: db.delete(scan);db.commit()
        if saved: delete_file(saved["file_path"])
        return JSONResponse({"ok":False,"message":str(exc)},status_code=400)
    except Exception:
        if scan: db.delete(scan);db.commit()
        if saved: delete_file(saved["file_path"])
        return JSONResponse({"ok":False,"message":"AI inference failed. Please contact the system administrator."},status_code=500)

@router.get("")
def history(request:Request,predicted_class:str="",review_status:str="",model_id:int|None=None,page:int=1,db:Session=Depends(get_db),user:User=Depends(researcher_or_admin)):
    cond=[] if user.role=="admin" else [Prediction.predicted_by==user.id]
    if predicted_class: cond.append(Prediction.predicted_class==predicted_class)
    if review_status: cond.append(Prediction.review_status==review_status)
    if model_id: cond.append(Prediction.ai_model_id==model_id)
    stmt=select(Prediction)
    if cond: stmt=stmt.where(and_(*cond))
    items=db.scalars(stmt.order_by(Prediction.created_at.desc()).offset((max(page,1)-1)*20).limit(20)).all();models=db.scalars(select(AIModel).order_by(AIModel.model_name)).all()
    return templates.TemplateResponse("predictions/history.html",context(request,user=user,predictions=items,models=models,page=page,predicted_class=predicted_class,review_status=review_status,model_id=model_id,csrf_token=csrf_token(request)))

@router.get("/{prediction_id}")
def result(prediction_id:int,request:Request,db:Session=Depends(get_db),user:User=Depends(researcher_or_admin)):
    return templates.TemplateResponse("predictions/result.html",context(request,user=user,prediction=authorized(db,user,prediction_id),csrf_token=csrf_token(request)))

@router.post("/{prediction_id}/review")
def review(prediction_id:int,request:Request,review_status:str=Form(...),review_note:str=Form(""),csrf:str=Form(...),db:Session=Depends(get_db),user:User=Depends(researcher_or_admin)):
    validate_csrf(request,csrf);p=authorized(db,user,prediction_id)
    if review_status not in {"Not Reviewed","Reviewed","Flagged"}: raise HTTPException(400,"Invalid review status")
    p.review_status=review_status;p.review_note=review_note.strip() or None;db.commit();log_activity(db,user.id,"Prediction Reviewed" if review_status=="Reviewed" else "Prediction Flagged",f"Updated prediction {p.id}",request.client.host if request.client else None)
    return RedirectResponse(f"/predictions/{p.id}",status_code=303)

@router.get("/scan/{scan_id}/image")
def protected_image(scan_id:int,db:Session=Depends(get_db),user:User=Depends(researcher_or_admin)):
    s=db.get(Scan,scan_id)
    if not s: raise HTTPException(404,"Image not found")
    if user.role!="admin" and s.uploaded_by!=user.id: raise HTTPException(403,"Access denied")
    return FileResponse(s.file_path,media_type=s.mime_type,filename=s.original_filename)
