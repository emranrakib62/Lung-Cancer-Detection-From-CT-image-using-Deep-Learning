from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User

def current_user(request: Request, db: Session = Depends(get_db)) -> User:
    user_id = request.session.get("user_id")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    user = db.get(User, int(user_id))
    if not user or user.status != "active":
        request.session.clear()
        raise HTTPException(status_code=401, detail="Account unavailable")
    return user

def admin_user(user: User = Depends(current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Administrator access required")
    return user

def researcher_or_admin(user: User = Depends(current_user)) -> User:
    if user.role not in {"admin", "researcher"}:
        raise HTTPException(status_code=403, detail="Access denied")
    return user
