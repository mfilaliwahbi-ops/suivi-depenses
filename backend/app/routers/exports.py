from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.user import ExportRequest
from app.services import export_service

router = APIRouter(prefix="/exports", tags=["exports"])

MONTH_NAMES = ["janvier","fevrier","mars","avril","mai","juin",
               "juillet","aout","septembre","octobre","novembre","decembre"]


@router.post("")
async def create_export(
    data: ExportRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if data.format not in ("xlsx", "pdf"):
        raise HTTPException(status_code=422, detail="format must be 'xlsx' or 'pdf'")

    content = await export_service.generate_export(
        db, user, data.format, data.period_year, data.period_month, data.category_ids
    )

    period = f"{MONTH_NAMES[data.period_month - 1]}-{data.period_year}"
    if data.format == "xlsx":
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        filename = f"spendtrack-{period}.xlsx"
    else:
        media_type = "application/pdf"
        filename = f"spendtrack-{period}.pdf"

    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
