import uuid
import httpx
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.user import User, UserRole
from app.models.organization import Organization
from app.core.config import settings

GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v3/userinfo"


async def exchange_google_code(code: str, code_verifier: str, redirect_uri: str) -> dict:
    async with httpx.AsyncClient() as client:
        r = await client.post(GOOGLE_TOKEN_URL, data={
            "code": code,
            "client_id": settings.google_client_id,
            "client_secret": settings.google_client_secret,
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code",
            "code_verifier": code_verifier,
        })
        r.raise_for_status()
        return r.json()


async def get_google_userinfo(access_token: str) -> dict:
    async with httpx.AsyncClient() as client:
        r = await client.get(GOOGLE_USERINFO_URL, headers={"Authorization": f"Bearer {access_token}"})
        r.raise_for_status()
        return r.json()


async def get_or_create_user(db: AsyncSession, userinfo: dict) -> User:
    oauth_sub = userinfo["sub"]
    email = userinfo["email"]
    full_name = userinfo.get("name", email)

    result = await db.execute(select(User).where(User.oauth_sub == oauth_sub))
    user = result.scalar_one_or_none()

    if not user:
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

    if not user:
        org = Organization(
            id=uuid.uuid4(),
            name=f"{full_name}'s workspace",
            slug=email.split("@")[0] + "-" + str(uuid.uuid4())[:8],
        )
        db.add(org)
        await db.flush()

        user = User(
            id=uuid.uuid4(),
            org_id=org.id,
            email=email,
            full_name=full_name,
            role=UserRole.ADMIN,
            oauth_sub=oauth_sub,
        )
        db.add(user)
        await db.flush()
    else:
        user.oauth_sub = oauth_sub
        user.full_name = full_name

    return user
