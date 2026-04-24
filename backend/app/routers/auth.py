import hashlib
import base64
import secrets
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from jose import JWTError
from app.database import get_db
from app.core.config import settings
from app.core.security import create_access_token, create_refresh_token, decode_token
from app.core.dependencies import get_current_user
from app.models.user import User
from app.services.auth_service import exchange_google_code, get_google_userinfo, get_or_create_user

router = APIRouter(prefix="/auth", tags=["auth"])
GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
COOKIE_SECURE = False  # Set True behind HTTPS in production


@router.get("/login")
async def login(request: Request):
    if not settings.google_client_id or not settings.google_client_secret:
        raise HTTPException(
            status_code=503,
            detail="Google OAuth non configuré. Définissez GOOGLE_CLIENT_ID et GOOGLE_CLIENT_SECRET dans le fichier .env.",
        )
    code_verifier = secrets.token_urlsafe(64)
    code_challenge = (
        base64.urlsafe_b64encode(hashlib.sha256(code_verifier.encode()).digest())
        .rstrip(b"=")
        .decode()
    )
    redirect_uri = str(request.base_url).rstrip("/") + "/auth/callback"
    params = "&".join([
        f"client_id={settings.google_client_id}",
        f"redirect_uri={redirect_uri}",
        "response_type=code",
        "scope=openid%20email%20profile",
        f"code_challenge={code_challenge}",
        "code_challenge_method=S256",
        "access_type=offline",
    ])
    resp = RedirectResponse(url=f"{GOOGLE_AUTH_URL}?{params}")
    resp.set_cookie("pkce_verifier", code_verifier, httponly=True, max_age=600, samesite="lax", secure=COOKIE_SECURE)
    return resp


@router.get("/callback")
async def callback(code: str, request: Request, db: AsyncSession = Depends(get_db)):
    code_verifier = request.cookies.get("pkce_verifier")
    if not code_verifier:
        raise HTTPException(status_code=400, detail="PKCE verifier missing")

    redirect_uri = str(request.base_url).rstrip("/") + "/auth/callback"
    try:
        tokens = await exchange_google_code(code, code_verifier, redirect_uri)
        userinfo = await get_google_userinfo(tokens["access_token"])
        user = await get_or_create_user(db, userinfo)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"OAuth2 exchange failed: {exc}")

    access_token = create_access_token(str(user.id), user.role.value)
    refresh_token = create_refresh_token(str(user.id))

    resp = RedirectResponse(url=f"{settings.frontend_url}?token={access_token}")
    resp.delete_cookie("pkce_verifier")
    resp.set_cookie(
        "refresh_token", refresh_token,
        httponly=True,
        max_age=settings.refresh_token_expire_days * 86400,
        samesite="lax",
        secure=COOKIE_SECURE,
    )
    return resp


@router.post("/refresh")
async def refresh(request: Request, db: AsyncSession = Depends(get_db)):
    import uuid
    from sqlalchemy import select
    rt = request.cookies.get("refresh_token")
    if not rt:
        raise HTTPException(status_code=401, detail="Refresh token missing")
    try:
        payload = decode_token(rt)
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Invalid token type")
        user_id = payload["sub"]
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    result = await db.execute(
        select(User).where(User.id == uuid.UUID(user_id), User.is_active == True)
    )
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return {"access_token": create_access_token(str(user.id), user.role.value)}


@router.post("/logout")
async def logout(response: Response):
    response.delete_cookie("refresh_token")
    return {"message": "Logged out"}


@router.get("/me")
async def me(user: User = Depends(get_current_user)):
    return {
        "id": str(user.id),
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role.value,
        "org_id": str(user.org_id),
    }
