from fastapi import APIRouter, Request, Depends
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import timedelta
from app.core.database import get_db
from app.core.security import get_password_hash, verify_password, create_access_token
from app.models.user import User
from app.utils.reset_token import create_reset_token, verify_reset_token, mark_token_as_used
from app.core.email import send_password_reset_email
from app.config import get_settings
settings = get_settings()

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

ACCESS_TOKEN_EXPIRE_MINUTES = 30


@router.get("/login")
async def login_page(request: Request):
    return templates.TemplateResponse("auth/login.html", {"request": request})


@router.post("/login")
async def login(
        request: Request,
        db: Session = Depends(get_db)
):
    form = await request.form()
    email = form.get("email")
    password = form.get("password")

    user = db.query(User).filter(User.email == email).first()

    if not user or not verify_password(password, user.hashed_password):
        return templates.TemplateResponse(
            "auth/login.html",
            {"request": request, "error": "Неверный email или пароль"}
        )

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=access_token_expires
    )

    response = RedirectResponse(url="/dashboard", status_code=303)
    response.set_cookie(
        key="access_token",
        value=f"Bearer {access_token}",
        httponly=True,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        secure=False,
        samesite="lax"
    )

    return response

@router.get("/register")
async def register_page(request: Request):
    return templates.TemplateResponse("auth/register.html", {"request": request})


@router.post("/register")
async def register(
        request: Request,
        db: Session = Depends(get_db)
):
    form = await request.form()
    email = form.get("email")
    username = form.get("username")
    password = form.get("password")
    confirm_password = form.get("confirm_password")

    errors = {}

    if password != confirm_password:
        errors["password"] = "Пароли не совпадают"

    if len(password) < 6:
        errors["password"] = "Пароль должен быть минимум 6 символов"

    existing_user = db.query(User).filter(
        (User.email == email) | (User.username == username)
    ).first()

    if existing_user:
        if existing_user.email == email:
            errors["email"] = "Email уже зарегистрирован"
        if existing_user.username == username:
            errors["username"] = "Имя пользователя уже занято"

    if errors:
        return templates.TemplateResponse(
            "auth/register.html",
            {"request": request, "errors": errors, "form_data": dict(form)}
        )

    hashed_password = get_password_hash(password)
    new_user = User(
        email=email,
        username=username,
        hashed_password=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    response = RedirectResponse(url="/auth/login", status_code=303)
    return response


@router.get("/logout")
async def logout():
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie("access_token")
    return response

@router.get("/forgot-password")
async def forgot_password_page(request: Request):
    return templates.TemplateResponse(
        "auth/forgot_password.html",
        {"request": request}
    )


@router.post("/forgot-password")
async def forgot_password(
        request: Request,
        db: Session = Depends(get_db)
):
    form = await request.form()
    email = form.get("email")

    user = db.query(User).filter(User.email == email).first()

    if user:
        raw_token = create_reset_token(db, user.id, expires_hours=1)
        reset_link = f"{settings.app_url}/auth/reset-password?token={raw_token}"

        # Отправляем email
        await send_password_reset_email(user.email, user.username, reset_link)
        print(f"Письмо отправлено на {user.email}")

    return templates.TemplateResponse(
        "auth/forgot_password_sent.html",
        {"request": request, "email": email}
    )


@router.get("/reset-password")
async def reset_password_page(
        request: Request,
        token: str,
        db: Session = Depends(get_db)
):
    user = verify_reset_token(db, token)

    if not user:
        return templates.TemplateResponse(
            "auth/reset_password_invalid.html",
            {"request": request}
        )

    return templates.TemplateResponse(
        "auth/reset_password.html",
        {"request": request, "token": token}
    )


@router.post("/reset-password")
async def reset_password(
        request: Request,
        db: Session = Depends(get_db)
):
    form = await request.form()
    token = form.get("token")
    password = form.get("password")
    confirm_password = form.get("confirm_password")

    if password != confirm_password:
        user = verify_reset_token(db, token)
        return templates.TemplateResponse(
            "auth/reset_password.html",
            {
                "request": request,
                "token": token,
                "error": "Пароли не совпадают"
            }
        )

    if len(password) < 6:
        user = verify_reset_token(db, token)
        return templates.TemplateResponse(
            "auth/reset_password.html",
            {
                "request": request,
                "token": token,
                "error": "Пароль должен быть минимум 6 символов"
            }
        )

    user = verify_reset_token(db, token)

    if not user:
        return templates.TemplateResponse(
            "auth/reset_password_invalid.html",
            {"request": request}
        )

    user.hashed_password = get_password_hash(password)

    mark_token_as_used(db, token)

    db.commit()

    return templates.TemplateResponse(
        "auth/reset_password_success.html",
        {"request": request}
    )