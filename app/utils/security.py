import secrets, time
from collections import defaultdict
from fastapi import HTTPException, Request
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
_attempts: dict[str, list[float]] = defaultdict(list)

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(password: str, password_hash: str) -> bool:
    return pwd_context.verify(password, password_hash)

def csrf_token(request: Request) -> str:
    token = request.session.get("csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        request.session["csrf_token"] = token
    return token

def validate_csrf(request: Request, submitted: str | None) -> None:
    expected = request.session.get("csrf_token")
    if not expected or not submitted or not secrets.compare_digest(expected, submitted):
        raise HTTPException(status_code=403, detail="Invalid CSRF token")

def enforce_login_rate_limit(key: str, limit: int = 6, window: int = 300) -> None:
    now = time.time()
    values = [x for x in _attempts[key] if now - x < window]
    if len(values) >= limit:
        raise HTTPException(status_code=429, detail="Too many login attempts. Please try again later.")
    values.append(now)
    _attempts[key] = values

def clear_login_attempts(key: str) -> None:
    _attempts.pop(key, None)
