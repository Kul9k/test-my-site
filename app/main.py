from fastapi import FastAPI, Request, Depends
from fastapi.templating import Jinja2Templates
from app.config import get_settings
from app.core.database import engine, Base
from app.core.dependencies import get_current_user
from app.routers import auth

Base.metadata.create_all(bind=engine)

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    debug=settings.debug
)

templates = Jinja2Templates(directory="app/templates")

app.include_router(auth.router, prefix="/auth", tags=["auth"])

@app.get("/")
async def home(request: Request, current_user=Depends(get_current_user)):
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "app_name": settings.app_name,
            "user": current_user
        }
    )


@app.get("/about")
async def about(request: Request, current_user=Depends(get_current_user)):
    return templates.TemplateResponse(
        "about.html",
        {
            "request": request,
            "app_name": settings.app_name,
            "user": current_user
        }
    )


@app.get("/dashboard")
async def dashboard(request: Request, current_user=Depends(get_current_user)):
    if not current_user:
        from fastapi.responses import RedirectResponse
        return RedirectResponse(url="/auth/login", status_code=303)

    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "app_name": settings.app_name,
            "user": current_user
        }
    )

@app.get("/api/hello")
async def api_hello():
    return {"message": "Hello from API!", "status": "success"}


@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    settings = get_settings()
    uvicorn.run(app, host="0.0.0.0", port=settings.port)