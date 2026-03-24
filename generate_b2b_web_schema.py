"""
Generate an Excel schema file for B2B Web columns.
Two columns: Column Name and Data Type.
"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side


def generate():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Schema Fields"

    hdr_font = Font(name="Calibri", bold=True, size=12, color="FFFFFF")
    hdr_fill = PatternFill(start_color="2B579A", end_color="2B579A", fill_type="solid")
    hdr_align = Alignment(horizontal="center", vertical="center")
    border = Border(
        left=Side(style="thin"), right=Side(style="thin"),
        top=Side(style="thin"), bottom=Side(style="thin"),
    )

    for col, header in enumerate(["Column Name", "Data Type"], 1):
        c = ws.cell(row=1, column=col, value=header)
        c.font, c.fill, c.alignment, c.border = hdr_font, hdr_fill, hdr_align, border

    fields = [
        ("B2Bweb.eventID",            "string"),
        ("B2Bweb.visitID",            "string"),
        ("B2Bweb.anonymousCookieId",  "string"),
        ("B2Bweb.emailAddress",       "string"),
        ("B2Bweb.accountKey",         "string"),
        ("B2Bweb.pageVisitTimestamp", "datetime"),
        ("B2Bweb.visitNum",           "integer"),
        ("B2Bweb.visitPageNum",       "integer"),
        ("B2Bweb.newOrRepeat",        "string"),
        ("B2Bweb.pageName",           "string"),
        ("B2Bweb.productName",        "string"),
        ("B2Bweb.eventType",          "string"),
        ("B2Bweb.campaignSource",     "string"),
        ("B2Bweb.journeyType",        "string"),
        ("B2Bweb.formSubmissionId",   "string"),
    ]

    data_font = Font(name="Calibri", size=11)
    data_align = Alignment(horizontal="left", vertical="center")
    for row, (col_name, dtype) in enumerate(fields, 2):
        for col, val in enumerate([col_name, dtype], 1):
            c = ws.cell(row=row, column=col, value=val)
            c.font, c.alignment, c.border = data_font, data_align, border

    ws.column_dimensions["A"].width = 36
    ws.column_dimensions["B"].width = 16
    ws.freeze_panes = "A2"

    out = "b2b_web_schema_template.xlsx"
    wb.save(out)
    print(f"[OK] Created: {out}")


if __name__ == "__main__":
    generate()
