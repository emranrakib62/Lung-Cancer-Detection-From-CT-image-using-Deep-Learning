from datetime import datetime
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from fastapi.templating import Jinja2Templates
from app.config import BASE_DIR
from app.models import ActivityLog, Case, Patient

templates = Jinja2Templates(directory=BASE_DIR / "app" / "templates")

def context(request, **kwargs):
    data = {"request": request}
    data.update(kwargs)
    return data

def log_activity(db: Session, user_id: int | None, activity_type: str, description: str, ip: str | None = None):
    db.add(ActivityLog(user_id=user_id, activity_type=activity_type, activity_description=description, ip_address=ip))
    db.commit()

def generate_patient_code(db: Session) -> str:
    return f"PAT-{datetime.utcnow().year}-{(db.scalar(select(func.count()).select_from(Patient)) or 0)+1:05d}"

def generate_case_number(db: Session) -> str:
    return f"CASE-{datetime.utcnow().year}-{(db.scalar(select(func.count()).select_from(Case)) or 0)+1:05d}"
