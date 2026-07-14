from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import researcher_or_admin
from app.models import AIModel, User
from app.utils.helpers import context, templates

router=APIRouter(prefix="/models",tags=["Models"])

@router.get("/comparison")
def comparison(request:Request,db:Session=Depends(get_db),user:User=Depends(researcher_or_admin)):
    models=db.scalars(select(AIModel).order_by(AIModel.model_category,AIModel.test_accuracy.desc(),AIModel.validation_accuracy.desc())).all();grouped={"Baseline":[],"Pretrained":[],"Hybrid":[]}
    for m in models: grouped.setdefault(m.model_category,[]).append(m)
    return templates.TemplateResponse("models/comparison.html",context(request,user=user,grouped=grouped))

@router.get("/{model_id}")
def details(model_id:int,request:Request,db:Session=Depends(get_db),user:User=Depends(researcher_or_admin)):
    m=db.get(AIModel,model_id)
    if not m: raise HTTPException(404,"Model not found")
    return templates.TemplateResponse("models/details.html",context(request,user=user,model=m))
