"""
ExportService — генерация Excel (.xlsx) и PDF отчётов с поддержкой кириллицы.

Шрифты: DejaVu Sans (app/fonts/) — поддерживает кириллицу, лицензия SIL OFL.
"""
import io
import os
import calendar
from decimal import Decimal
from datetime import datetime
from pathlib import Path

# ── Excel ─────────────────────────────────────────────────────────────────────
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# ── PDF ───────────────────────────────────────────────────────────────────────
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle,
    Paragraph, Spacer, HRFlowable,
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_LEFT

# ── Пути к шрифтам ────────────────────────────────────────────────────────────
_FONTS_DIR = Path(__file__).parent.parent / "fonts"
_FONT_REGULAR = str(_FONTS_DIR / "DejaVuSans.ttf")
_FONT_BOLD    = str(_FONTS_DIR / "DejaVuSans-Bold.ttf")

# Регистрируем шрифты один раз при импорте модуля
pdfmetrics.registerFont(TTFont("DejaVu",     _FONT_REGULAR))
pdfmetrics.registerFont(TTFont("DejaVu-Bold",_FONT_BOLD))

# ── Цветовая палитра ──────────────────────────────────────────────────────────
PURPLE       = "6D28D9"
PURPLE_LIGHT = "EDE9FE"
DARK_BG      = "1E1B4B"
HEADER_BG    = "4C1D95"
ROW_ALT      = "F5F3FF"
BORDER_CLR   = "DDD6FE"
TEXT_DARK    = "1F2937"
TEXT_GRAY    = "6B7280"
GREEN        = "16A34A"
RED          = "DC2626"
YELLOW       = "CA8A04"


# ═══════════════════════════════════════════════════════════════════════════
#  EXCEL HELPERS
# ═══════════════════════════════════════════════════════════════════════════

def _xl_set_col_widths(ws, widths: list):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def _xl_write_title(ws, title: str, subtitle: str, ncols: int):
    ws.row_dimensions[1].height = 36
    ws.row_dimensions[2].height = 20
    ws.row_dimensions[3].height = 6

    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    c = ws.cell(1, 1, title)
    c.font      = Font(bold=True, color="FFFFFF", size=14)
    c.fill      = PatternFill("solid", fgColor=DARK_BG)
    c.alignment = Alignment(horizontal="left", vertical="center")

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncols)
    c2 = ws.cell(2, 1, subtitle)
    c2.font      = Font(color=PURPLE_LIGHT, size=10, italic=True)
    c2.fill      = PatternFill("solid", fgColor=DARK_BG)
    c2.alignment = Alignment(horizontal="left", vertical="center")


def _xl_write_headers(ws, row: int, headers: list):
    ws.row_dimensions[row].height = 28
    for col, h in enumerate(headers, 1):
        c = ws.cell(row, col, h)
        c.font      = Font(bold=True, color="FFFFFF", size=11)
        c.fill      = PatternFill("solid", fgColor=HEADER_BG)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border    = Border(
            bottom=Side(style="medium", color=PURPLE),
            right=Side(style="thin", color="FFFFFF"),
        )


def _xl_write_row(ws, row: int, values: list, alt: bool = False):
    ws.row_dimensions[row].height = 22
    fill   = PatternFill("solid", fgColor=ROW_ALT if alt else "FFFFFF")
    border = Border(
        bottom=Side(style="thin", color=BORDER_CLR),
        right=Side(style="thin",  color=BORDER_CLR),
    )
    for col, val in enumerate(values, 1):
        c = ws.cell(row, col, val)
        c.fill      = fill
        c.border    = border
        c.alignment = Alignment(vertical="center")
        c.font      = Font(color=TEXT_DARK, size=10)


# ═══════════════════════════════════════════════════════════════════════════
#  PDF HELPERS
# ═══════════════════════════════════════════════════════════════════════════

def _ps(name, **kw):
    """Быстрое создание ParagraphStyle с DejaVu."""
    defaults = dict(fontName="DejaVu", fontSize=9, leading=14, alignment=TA_LEFT)
    defaults.update(kw)
    return ParagraphStyle(name, **defaults)


def _pdf_table_style(n_data_rows: int) -> TableStyle:
    row_colors = []
    for i in range(n_data_rows):
        bg = colors.white if i % 2 == 0 else colors.HexColor("#" + ROW_ALT)
        row_colors.append(("BACKGROUND", (0, i + 1), (-1, i + 1), bg))

    cmds = [
        # Заголовок
        ("BACKGROUND",   (0, 0), (-1, 0), colors.HexColor("#" + HEADER_BG)),
        ("TEXTCOLOR",    (0, 0), (-1, 0), colors.white),
        ("FONTNAME",     (0, 0), (-1, 0), "DejaVu-Bold"),
        ("FONTSIZE",     (0, 0), (-1, 0), 9),
        ("ALIGN",        (0, 0), (-1, 0), "CENTER"),
        ("TOPPADDING",   (0, 0), (-1, 0), 8),
        ("BOTTOMPADDING",(0, 0), (-1, 0), 8),
        ("LINEBELOW",    (0, 0), (-1, 0), 2, colors.HexColor("#" + PURPLE)),
        # Данные
        ("FONTNAME",     (0, 1), (-1, -1), "DejaVu"),
        ("FONTSIZE",     (0, 1), (-1, -1), 9),
        ("ALIGN",        (0, 1), (-1, -1), "LEFT"),
        ("VALIGN",       (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",   (0, 1), (-1, -1), 6),
        ("BOTTOMPADDING",(0, 1), (-1, -1), 6),
        ("LEFTPADDING",  (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("LINEBELOW",    (0, 1), (-1, -1), 0.5, colors.HexColor("#" + BORDER_CLR)),
    ] + row_colors
    return TableStyle(cmds)


def _pdf_stat_table(stats: list) -> Table:
    """Карточки со статистикой: [(label, value, color_hex), ...]"""
    cell_style = _ps("stat_cell", fontSize=8, leading=18)
    data = [[
        Paragraph(
            f'<font name="DejaVu" size="8" color="#{TEXT_GRAY}">{lbl}</font><br/>'
            f'<font name="DejaVu-Bold" size="18" color="#{clr}">{val}</font>',
            cell_style,
        )
        for lbl, val, clr in stats
    ]]
    col_w = [4.5 * cm] * len(stats)
    t = Table(data, colWidths=col_w)
    t.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, -1), colors.HexColor("#" + PURPLE_LIGHT)),
        ("BOX",          (0, 0), (-1, -1), 1, colors.HexColor("#" + BORDER_CLR)),
        ("INNERGRID",    (0, 0), (-1, -1), 0.5, colors.HexColor("#" + BORDER_CLR)),
        ("TOPPADDING",   (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 12),
        ("LEFTPADDING",  (0, 0), (-1, -1), 14),
    ]))
    return t


def _pdf_story_header(title: str, subtitle: str) -> list:
    generated = datetime.now().strftime("%d.%m.%Y %H:%M")
    return [
        Paragraph(title,    _ps("title",    fontName="DejaVu-Bold", fontSize=20,
                                            textColor=colors.HexColor("#" + DARK_BG), spaceAfter=4)),
        Paragraph(subtitle, _ps("sub",      fontSize=10,
                                            textColor=colors.HexColor("#" + TEXT_GRAY), spaceAfter=12)),
        HRFlowable(width="100%", thickness=2,
                   color=colors.HexColor("#" + PURPLE), spaceAfter=14),
        Paragraph(f'Сформирован: {generated}',
                  _ps("gen", fontSize=8, textColor=colors.HexColor("#" + TEXT_GRAY))),
        Spacer(1, 14),
    ]


def _colored_para(text: str, color_hex: str, bold: bool = True) -> Paragraph:
    fname = "DejaVu-Bold" if bold else "DejaVu"
    return Paragraph(
        f'<font name="{fname}" color="#{color_hex}">{text}</font>',
        _ps("cp"),
    )


# ═══════════════════════════════════════════════════════════════════════════
#  EXPORT SERVICE
# ═══════════════════════════════════════════════════════════════════════════

class ExportService:

    # ── ВЫРУЧКА ───────────────────────────────────────────────────────────

    @staticmethod
    def revenue_excel(data) -> bytes:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Выручка"
        ws.sheet_view.showGridLines = False

        _xl_write_title(ws, "Отчёт: Выручка", f"Период: {data.period}", 3)
        _xl_write_headers(ws, 4, ["Период", "Выручка (руб.)", "Продано абонементов"])
        _xl_write_row(ws, 5, [data.period, float(data.total_revenue), data.subscriptions_sold])

        ws.cell(5, 2).font          = Font(bold=True, color=GREEN, size=12)
        ws.cell(5, 2).number_format = '#,##0.00'
        _xl_set_col_widths(ws, [20, 24, 26])

        buf = io.BytesIO()
        wb.save(buf)
        return buf.getvalue()

    @staticmethod
    def revenue_pdf(data) -> bytes:
        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4,
            leftMargin=2*cm, rightMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)

        story = _pdf_story_header("Отчёт: Выручка", f"Период: {data.period}")
        story.append(_pdf_stat_table([
            ("Выручка",              f"{data.total_revenue} руб.", GREEN),
            ("Продано абонементов",  str(data.subscriptions_sold), PURPLE),
            ("Период",               data.period,                  TEXT_GRAY),
        ]))
        story.append(Spacer(1, 20))

        table_data = [
            ["Период", "Выручка (руб.)", "Продано абонементов"],
            [data.period, str(data.total_revenue), str(data.subscriptions_sold)],
        ]
        t = Table(table_data, colWidths=[5*cm, 6*cm, 6*cm])
        t.setStyle(_pdf_table_style(1))
        story.append(t)

        doc.build(story)
        return buf.getvalue()

    # ── ЗАГРУЖЕННОСТЬ ЗАЛОВ ───────────────────────────────────────────────

    @staticmethod
    def hall_load_excel(data: list) -> bytes:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Загруженность залов"
        ws.sheet_view.showGridLines = False

        headers = ["День", "Время", "Стиль танца", "Макс.", "Записано", "Загруженность %"]
        _xl_write_title(ws, "Отчёт: Загруженность залов",
                        f"Сформирован: {datetime.now().strftime('%d.%m.%Y')}", len(headers))
        _xl_write_headers(ws, 4, headers)

        for i, row in enumerate(data):
            alt = i % 2 == 1
            _xl_write_row(ws, 5 + i, [
                row.day_of_week, row.time_slot, row.dance_style,
                row.max_capacity, row.enrolled, row.load_percent,
            ], alt)
            pct = row.load_percent
            c = ws.cell(5 + i, 6)
            c.font          = Font(bold=True, size=10,
                                   color=RED if pct >= 80 else YELLOW if pct >= 50 else GREEN)
            c.number_format = '0.0'

        _xl_set_col_widths(ws, [18, 10, 24, 10, 12, 18])
        buf = io.BytesIO()
        wb.save(buf)
        return buf.getvalue()

    @staticmethod
    def hall_load_pdf(data: list) -> bytes:
        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4,
            leftMargin=1.5*cm, rightMargin=1.5*cm, topMargin=2*cm, bottomMargin=2*cm)

        story = _pdf_story_header("Отчёт: Загруженность залов",
                                  f"Сформирован: {datetime.now().strftime('%d.%m.%Y')}")

        total    = len(data)
        avg_load = round(sum(r.load_percent for r in data) / total, 1) if total else 0
        full     = sum(1 for r in data if r.load_percent >= 80)
        story.append(_pdf_stat_table([
            ("Всего занятий",         str(total),        PURPLE),
            ("Средняя загруженность", f"{avg_load}%",    YELLOW),
            ("Заполнено >80%",        str(full),         RED),
        ]))
        story.append(Spacer(1, 20))

        table_data = [["День", "Время", "Стиль", "Макс.", "Записано", "Загруженность"]]
        for row in data:
            pct   = row.load_percent
            color = RED if pct >= 80 else YELLOW if pct >= 50 else GREEN
            table_data.append([
                row.day_of_week,
                row.time_slot,
                row.dance_style,
                str(row.max_capacity),
                str(row.enrolled),
                _colored_para(f"{pct}%", color),
            ])

        col_w = [3.5*cm, 2.5*cm, 4.5*cm, 2*cm, 2.5*cm, 3.5*cm]
        t = Table(table_data, colWidths=col_w, repeatRows=1)
        t.setStyle(_pdf_table_style(len(data)))
        story.append(t)

        doc.build(story)
        return buf.getvalue()

    # ── ЭФФЕКТИВНОСТЬ ТРЕНЕРОВ ────────────────────────────────────────────

    @staticmethod
    def teachers_excel(data: list) -> bytes:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Тренеры"
        ws.sheet_view.showGridLines = False

        headers = ["Тренер", "Занятий", "Учеников", "Посещаемость %"]
        _xl_write_title(ws, "Отчёт: Эффективность тренеров",
                        f"Сформирован: {datetime.now().strftime('%d.%m.%Y')}", len(headers))
        _xl_write_headers(ws, 4, headers)

        for i, row in enumerate(data):
            alt = i % 2 == 1
            _xl_write_row(ws, 5 + i, [
                row.teacher_name, row.total_classes,
                row.total_students, row.avg_attendance_rate,
            ], alt)
            rate = row.avg_attendance_rate
            c = ws.cell(5 + i, 4)
            c.font          = Font(bold=True, size=10,
                                   color=GREEN if rate >= 70 else YELLOW if rate >= 40 else RED)
            c.number_format = '0.0'

        _xl_set_col_widths(ws, [30, 14, 14, 20])
        buf = io.BytesIO()
        wb.save(buf)
        return buf.getvalue()

    @staticmethod
    def teachers_pdf(data: list) -> bytes:
        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4,
            leftMargin=2*cm, rightMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)

        story = _pdf_story_header("Отчёт: Эффективность тренеров",
                                  f"Сформирован: {datetime.now().strftime('%d.%m.%Y')}")

        avg_rate = round(sum(r.avg_attendance_rate for r in data) / len(data), 1) if data else 0
        story.append(_pdf_stat_table([
            ("Тренеров",             str(len(data)), PURPLE),
            ("Средняя посещаемость", f"{avg_rate}%", GREEN),
        ]))
        story.append(Spacer(1, 20))

        table_data = [["Тренер", "Занятий", "Учеников", "Посещаемость"]]
        for row in data:
            rate  = row.avg_attendance_rate
            color = GREEN if rate >= 70 else YELLOW if rate >= 40 else RED
            table_data.append([
                row.teacher_name,
                str(row.total_classes),
                str(row.total_students),
                _colored_para(f"{rate}%", color),
            ])

        t = Table(table_data, colWidths=[6*cm, 3*cm, 3*cm, 4*cm], repeatRows=1)
        t.setStyle(_pdf_table_style(len(data)))
        story.append(t)

        doc.build(story)
        return buf.getvalue()

    # ── RETENTION ─────────────────────────────────────────────────────────

    @staticmethod
    def retention_excel(data) -> bytes:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Retention"
        ws.sheet_view.showGridLines = False

        headers = ["Период", "Новые клиенты", "Вернувшиеся", "Ушедшие", "Retention Rate %"]
        _xl_write_title(ws, "Отчёт: Удержание клиентов (Retention)",
                        f"Период: {data.month}", len(headers))
        _xl_write_headers(ws, 4, headers)
        _xl_write_row(ws, 5, [
            data.month, data.new_students, data.returning_students,
            data.churned_students, data.retention_rate,
        ])

        ws.cell(5, 2).font = Font(bold=True, color=PURPLE, size=11)
        ws.cell(5, 3).font = Font(bold=True, color=GREEN,  size=11)
        ws.cell(5, 4).font = Font(bold=True, color=RED,    size=11)
        rate = data.retention_rate
        ws.cell(5, 5).font = Font(bold=True, size=11,
            color=GREEN if rate >= 60 else YELLOW if rate >= 30 else RED)
        ws.cell(5, 5).number_format = '0.0'

        _xl_set_col_widths(ws, [16, 18, 18, 14, 22])
        buf = io.BytesIO()
        wb.save(buf)
        return buf.getvalue()

    @staticmethod
    def retention_pdf(data) -> bytes:
        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4,
            leftMargin=2*cm, rightMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)

        story = _pdf_story_header("Отчёт: Удержание клиентов", f"Период: {data.month}")

        rate_color = GREEN if data.retention_rate >= 60 else YELLOW if data.retention_rate >= 30 else RED
        story.append(_pdf_stat_table([
            ("Новые клиенты",   str(data.new_students),       PURPLE),
            ("Вернувшиеся",     str(data.returning_students), GREEN),
            ("Ушедшие",         str(data.churned_students),   RED),
            ("Retention Rate",  f"{data.retention_rate}%",    rate_color),
        ]))
        story.append(Spacer(1, 20))

        table_data = [
            ["Показатель",           "Значение"],
            ["Период",               data.month],
            ["Новые клиенты",        str(data.new_students)],
            ["Вернувшиеся клиенты",  str(data.returning_students)],
            ["Ушедшие клиенты",      str(data.churned_students)],
            ["Retention Rate",       f"{data.retention_rate}%"],
        ]
        t = Table(table_data, colWidths=[8*cm, 8*cm], repeatRows=1)
        t.setStyle(_pdf_table_style(5))
        story.append(t)

        doc.build(story)
        return buf.getvalue()
