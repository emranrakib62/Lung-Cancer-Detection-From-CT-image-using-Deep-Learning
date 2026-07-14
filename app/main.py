from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from app.config import BASE_DIR, settings
from app.routers import admin, auth, cases, dashboard, model_comparison, patients, predictions, profile, reports
from app.utils.helpers import templates

app=FastAPI(title=settings.app_name,debug=settings.debug)
app.add_middleware(SessionMiddleware,secret_key=settings.secret_key,max_age=settings.session_expire_minutes*60,same_site="lax",https_only=settings.app_env.lower()=="production")
static=BASE_DIR/"app"/"static";static.mkdir(parents=True,exist_ok=True);app.mount("/static",StaticFiles(directory=static),name="static")
for r in [auth.router,dashboard.router,patients.router,cases.router,predictions.router,model_comparison.router,reports.router,profile.router,admin.router]: app.include_router(r)

@app.get("/health")
def health(): return {"status":"ok","application":settings.app_name}

@app.exception_handler(HTTPException)
async def http_error(request:Request,exc:HTTPException):
    return templates.TemplateResponse("errors/error.html",{"request":request,"status_code":exc.status_code,"message":str(exc.detail)},status_code=exc.status_code)

@app.exception_handler(Exception)
async def unhandled(request:Request,exc:Exception):
    return templates.TemplateResponse("errors/error.html",{"request":request,"status_code":500,"message":"An unexpected server error occurred."},status_code=500)
