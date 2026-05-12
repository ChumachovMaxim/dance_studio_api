"""
Роутер для роли ДИРЕКТОР:
- полный доступ к аналитике
- экспорт отчётов (JSON / CSV / Excel / PDF)
"""
import csv
import io
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import require_roles
from app.schemas.analytics import RevenueReport, HallLoadReport, TeacherEfficiencyReport, RetentionReport
from app.services.analytics_service import AnalyticsService
from app.services.export_service import ExportService

router = APIRouter(prefix="/api/director", tags=["Director"])

# ── Аналитика ─────────────────────────────────────────────────────────────────

@router.get("/analytics/revenue", response_model=RevenueReport, summary="Выручка за месяц")
async def revenue(
    year: int = Query(..., ge=2000, le=2100),
    month: int = Query(..., ge=1, le=12),
    current_user=Depends(require_roles("director")),
    db: AsyncSession = Depends(get_db),
):
    return await AnalyticsService.revenue_report(db, year, month)


@router.get("/analytics/hall-load", response_model=list[HallLoadReport], summary="Загруженность залов")
async def hall_load(
    current_user=Depends(require_roles("director")),
    db: AsyncSession = Depends(get_db),
):
    return await AnalyticsService.hall_load_report(db)


@router.get("/analytics/teacher-efficiency", response_model=list[TeacherEfficiencyReport],
            summary="Эффективность тренеров")
async def teacher_efficiency(
    current_user=Depends(require_roles("director")),
    db: AsyncSession = Depends(get_db),
):
    return await AnalyticsService.teacher_efficiency(db)


@router.get("/analytics/retention", response_model=RetentionReport, summary="Удержание клиентов")
async def retention(
    year: int = Query(..., ge=2000, le=2100),
    month: int = Query(..., ge=1, le=12),
    current_user=Depends(require_roles("director")),
    db: AsyncSession = Depends(get_db),
):
    return await AnalyticsService.retention_report(db, year, month)


# ═══════════════════════════════════════════════════════════════════════════
#  ЭКСПОРТ — ВЫРУЧКА
# ═══════════════════════════════════════════════════════════════════════════

@router.get("/export/revenue/json", summary="Выручка → JSON")
async def export_revenue_json(
    year: int = Query(...), month: int = Query(..., ge=1, le=12),
    current_user=Depends(require_roles("director")), db: AsyncSession = Depends(get_db),
):
    return (await AnalyticsService.revenue_report(db, year, month)).model_dump()


@router.get("/export/revenue/csv", summary="Выручка → CSV")
async def export_revenue_csv(
    year: int = Query(...), month: int = Query(..., ge=1, le=12),
    current_user=Depends(require_roles("director")), db: AsyncSession = Depends(get_db),
):
    data = await AnalyticsService.revenue_report(db, year, month)
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=data.model_dump().keys())
    w.writeheader(); w.writerow(data.model_dump())
    out.seek(0)
    return StreamingResponse(iter([out.getvalue()]), media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=revenue_{year}_{month:02d}.csv"})


@router.get("/export/revenue/excel", summary="Выручка → Excel (.xlsx)")
async def export_revenue_excel(
    year: int = Query(...), month: int = Query(..., ge=1, le=12),
    current_user=Depends(require_roles("director")), db: AsyncSession = Depends(get_db),
):
    data = await AnalyticsService.revenue_report(db, year, month)
    content = ExportService.revenue_excel(data)
    return StreamingResponse(io.BytesIO(content),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=revenue_{year}_{month:02d}.xlsx"})


@router.get("/export/revenue/pdf", summary="Выручка → PDF")
async def export_revenue_pdf(
    year: int = Query(...), month: int = Query(..., ge=1, le=12),
    current_user=Depends(require_roles("director")), db: AsyncSession = Depends(get_db),
):
    data = await AnalyticsService.revenue_report(db, year, month)
    content = ExportService.revenue_pdf(data)
    return StreamingResponse(io.BytesIO(content), media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=revenue_{year}_{month:02d}.pdf"})


# ═══════════════════════════════════════════════════════════════════════════
#  ЭКСПОРТ — ЗАГРУЖЕННОСТЬ ЗАЛОВ
# ═══════════════════════════════════════════════════════════════════════════

@router.get("/export/hall-load/json", summary="Загруженность залов → JSON")
async def export_hall_load_json(
    current_user=Depends(require_roles("director")), db: AsyncSession = Depends(get_db),
):
    return [r.model_dump() for r in await AnalyticsService.hall_load_report(db)]


@router.get("/export/hall-load/csv", summary="Загруженность залов → CSV")
async def export_hall_load_csv(
    current_user=Depends(require_roles("director")), db: AsyncSession = Depends(get_db),
):
    data = await AnalyticsService.hall_load_report(db)
    out = io.StringIO()
    if data:
        w = csv.DictWriter(out, fieldnames=data[0].model_dump().keys())
        w.writeheader()
        for row in data: w.writerow(row.model_dump())
    out.seek(0)
    return StreamingResponse(iter([out.getvalue()]), media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=hall_load.csv"})


@router.get("/export/hall-load/excel", summary="Загруженность залов → Excel (.xlsx)")
async def export_hall_load_excel(
    current_user=Depends(require_roles("director")), db: AsyncSession = Depends(get_db),
):
    data = await AnalyticsService.hall_load_report(db)
    content = ExportService.hall_load_excel(data)
    return StreamingResponse(io.BytesIO(content),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=hall_load.xlsx"})


@router.get("/export/hall-load/pdf", summary="Загруженность залов → PDF")
async def export_hall_load_pdf(
    current_user=Depends(require_roles("director")), db: AsyncSession = Depends(get_db),
):
    data = await AnalyticsService.hall_load_report(db)
    content = ExportService.hall_load_pdf(data)
    return StreamingResponse(io.BytesIO(content), media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=hall_load.pdf"})


# ═══════════════════════════════════════════════════════════════════════════
#  ЭКСПОРТ — ТРЕНЕРЫ
# ═══════════════════════════════════════════════════════════════════════════

@router.get("/export/teachers/csv", summary="Тренеры → CSV")
async def export_teachers_csv(
    current_user=Depends(require_roles("director")), db: AsyncSession = Depends(get_db),
):
    data = await AnalyticsService.teacher_efficiency(db)
    out = io.StringIO()
    if data:
        w = csv.DictWriter(out, fieldnames=data[0].model_dump().keys())
        w.writeheader()
        for row in data: w.writerow(row.model_dump())
    out.seek(0)
    return StreamingResponse(iter([out.getvalue()]), media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=teachers.csv"})


@router.get("/export/teachers/excel", summary="Тренеры → Excel (.xlsx)")
async def export_teachers_excel(
    current_user=Depends(require_roles("director")), db: AsyncSession = Depends(get_db),
):
    data = await AnalyticsService.teacher_efficiency(db)
    content = ExportService.teachers_excel(data)
    return StreamingResponse(io.BytesIO(content),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=teachers.xlsx"})


@router.get("/export/teachers/pdf", summary="Тренеры → PDF")
async def export_teachers_pdf(
    current_user=Depends(require_roles("director")), db: AsyncSession = Depends(get_db),
):
    data = await AnalyticsService.teacher_efficiency(db)
    content = ExportService.teachers_pdf(data)
    return StreamingResponse(io.BytesIO(content), media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=teachers.pdf"})


# ═══════════════════════════════════════════════════════════════════════════
#  ЭКСПОРТ — RETENTION
# ═══════════════════════════════════════════════════════════════════════════

@router.get("/export/retention/excel", summary="Retention → Excel (.xlsx)")
async def export_retention_excel(
    year: int = Query(...), month: int = Query(..., ge=1, le=12),
    current_user=Depends(require_roles("director")), db: AsyncSession = Depends(get_db),
):
    data = await AnalyticsService.retention_report(db, year, month)
    content = ExportService.retention_excel(data)
    return StreamingResponse(io.BytesIO(content),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=retention_{year}_{month:02d}.xlsx"})


@router.get("/export/retention/pdf", summary="Retention → PDF")
async def export_retention_pdf(
    year: int = Query(...), month: int = Query(..., ge=1, le=12),
    current_user=Depends(require_roles("director")), db: AsyncSession = Depends(get_db),
):
    data = await AnalyticsService.retention_report(db, year, month)
    content = ExportService.retention_pdf(data)
    return StreamingResponse(io.BytesIO(content), media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=retention_{year}_{month:02d}.pdf"})
