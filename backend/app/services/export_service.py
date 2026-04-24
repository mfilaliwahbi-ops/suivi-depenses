import io
import uuid
from decimal import Decimal
from datetime import datetime
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from app.models.expense import Expense
from app.models.user import User, UserRole


async def _fetch_expenses(
    db: AsyncSession,
    user: User,
    year: int,
    month: int,
    category_ids: list[uuid.UUID],
) -> list[Expense]:
    from sqlalchemy import func
    q = (
        select(Expense)
        .options(selectinload(Expense.category), selectinload(Expense.user))
        .where(
            func.extract("year", Expense.expense_date) == year,
            func.extract("month", Expense.expense_date) == month,
        )
    )
    if user.role == UserRole.MEMBER:
        q = q.where(Expense.user_id == user.id)
    else:
        q = q.where(Expense.org_id == user.org_id)

    if category_ids:
        q = q.where(Expense.category_id.in_(category_ids))

    q = q.order_by(Expense.expense_date.desc())
    result = await db.execute(q)
    return list(result.scalars().all())


def build_xlsx(expenses: list[Expense]) -> bytes:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Dépenses"

    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill("solid", fgColor="1A1A18")
    headers = ["Date", "Titre", "Catégorie", "Collaborateur", "Montant (€)", "Note"]

    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center")

    ws.column_dimensions["A"].width = 12
    ws.column_dimensions["B"].width = 35
    ws.column_dimensions["C"].width = 18
    ws.column_dimensions["D"].width = 20
    ws.column_dimensions["E"].width = 14
    ws.column_dimensions["F"].width = 40

    for row, exp in enumerate(expenses, 2):
        ws.cell(row=row, column=1, value=str(exp.expense_date))
        ws.cell(row=row, column=2, value=exp.title)
        ws.cell(row=row, column=3, value=exp.category.name if exp.category else "—")
        ws.cell(row=row, column=4, value=exp.user.full_name if exp.user else "—")
        amount_cell = ws.cell(row=row, column=5, value=float(exp.amount))
        amount_cell.number_format = '#,##0.00 €'
        ws.cell(row=row, column=6, value=exp.note or "")

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def build_pdf(expenses: list[Expense], year: int, month: int) -> bytes:
    from weasyprint import HTML

    month_names = ["Janvier","Février","Mars","Avril","Mai","Juin",
                   "Juillet","Août","Septembre","Octobre","Novembre","Décembre"]
    period = f"{month_names[month - 1]} {year}"
    total = sum(e.amount for e in expenses)

    rows = ""
    for exp in expenses:
        rows += f"""
        <tr>
          <td>{exp.expense_date}</td>
          <td>{exp.title}</td>
          <td>{exp.category.name if exp.category else '—'}</td>
          <td>{exp.user.full_name if exp.user else '—'}</td>
          <td class="amount">{exp.amount:,.2f} €</td>
        </tr>"""

    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
  body {{ font-family: sans-serif; font-size: 12px; color: #1a1a18; margin: 32px; }}
  h1 {{ font-size: 22px; margin-bottom: 4px; }}
  .period {{ color: #8a8a82; margin-bottom: 24px; }}
  table {{ width: 100%; border-collapse: collapse; }}
  th {{ background: #1a1a18; color: #fff; padding: 8px 10px; text-align: left; font-size: 10px; text-transform: uppercase; letter-spacing: .06em; }}
  td {{ padding: 8px 10px; border-bottom: 1px solid #e8e4da; }}
  tr:hover td {{ background: #f7f5f0; }}
  .amount {{ text-align: right; font-weight: 600; color: #c25c4a; }}
  .total-row td {{ font-weight: bold; border-top: 2px solid #1a1a18; }}
</style>
</head><body>
  <h1>SpendTrack — Rapport de dépenses</h1>
  <div class="period">{period} · {len(expenses)} transactions</div>
  <table>
    <thead><tr><th>Date</th><th>Titre</th><th>Catégorie</th><th>Collaborateur</th><th>Montant</th></tr></thead>
    <tbody>
      {rows}
      <tr class="total-row">
        <td colspan="4">Total</td>
        <td class="amount">{total:,.2f} €</td>
      </tr>
    </tbody>
  </table>
</body></html>"""

    return HTML(string=html).write_pdf()


async def generate_export(
    db: AsyncSession,
    user: User,
    fmt: str,
    year: int,
    month: int,
    category_ids: list[uuid.UUID],
) -> bytes:
    expenses = await _fetch_expenses(db, user, year, month, category_ids)
    if fmt == "xlsx":
        return build_xlsx(expenses)
    return build_pdf(expenses, year, month)
