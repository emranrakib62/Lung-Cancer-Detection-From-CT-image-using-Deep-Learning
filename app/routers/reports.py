from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import researcher_or_admin
from app.models import Prediction, User
from app.services.report_service import build_prediction_pdf
from app.utils.helpers import context, log_activity, templates

router=APIRouter(prefix="/reports",tags=["Reports"])

@router.get("")
def index(request:Request,db:Session=Depends(get_db),user:User=Depends(researcher_or_admin)):
    stmt=select(Prediction)
    if user.role!="admin": stmt=stmt.where(Prediction.predicted_by==user.id)
    items=db.scalars(stmt.order_by(Prediction.created_at.desc()).limit(100)).all()
    return templates.TemplateResponse("reports/index.html",context(request,user=user,predictions=items))

@router.get("/prediction/{prediction_id}.pdf")
def pdf(prediction_id:int,request:Request,db:Session=Depends(get_db),user:User=Depends(researcher_or_admin)):
    p=db.get(Prediction,prediction_id)
    if not p or (user.role!="admin" and p.predicted_by!=user.id): raise HTTPException(404,"Prediction not found")
    data=build_prediction_pdf(p);log_activity(db,user.id,"PDF Report Generated",f"Generated report for prediction {p.id}",request.client.host if request.client else None)
    return Response(data,media_type="application/pdf",headers={"Content-Disposition":f'attachment; filename="prediction-{p.id}.pdf"'})
