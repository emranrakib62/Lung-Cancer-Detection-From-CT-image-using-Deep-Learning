from fastapi import APIRouter, Depends, Request
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import researcher_or_admin
from app.models import AIModel, Case, Prediction, Scan, User
from app.utils.helpers import context, templates
from app.utils.security import csrf_token

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("")
def dashboard(request: Request, db: Session = Depends(get_db), user: User = Depends(researcher_or_admin)):
    counts = {"cases": db.scalar(select(func.count()).select_from(Case).where(Case.created_by==user.id)) or 0, "scans": db.scalar(select(func.count()).select_from(Scan).where(Scan.uploaded_by==user.id)) or 0, "predictions": db.scalar(select(func.count()).select_from(Prediction).where(Prediction.predicted_by==user.id)) or 0}
    for cls in ["Benign","Malignant","Normal"]: counts[cls.lower()] = db.scalar(select(func.count()).select_from(Prediction).where(Prediction.predicted_by==user.id, Prediction.predicted_class==cls)) or 0
    recent = db.scalars(select(Prediction).where(Prediction.predicted_by==user.id).order_by(Prediction.created_at.desc()).limit(8)).all()
    default_model = db.scalar(select(AIModel).where(AIModel.is_default.is_(True)))
    return templates.TemplateResponse("dashboard/index.html", context(request,user=user,counts=counts,recent=recent,default_model=default_model,csrf_token=csrf_token(request)))
