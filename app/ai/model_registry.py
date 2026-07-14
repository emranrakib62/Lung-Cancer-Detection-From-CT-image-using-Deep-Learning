from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import AIModel

def get_default_model(db: Session):
    return db.scalar(select(AIModel).where(AIModel.is_default.is_(True), AIModel.status == "active")) or db.scalar(select(AIModel).where(AIModel.status == "active").order_by(AIModel.test_accuracy.desc()))

def get_model_by_code(db: Session, code: str):
    return db.scalar(select(AIModel).where(AIModel.model_code == code, AIModel.status == "active"))
