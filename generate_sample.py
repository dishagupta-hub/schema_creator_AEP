"""
Generate a sample Excel file for AEP Schema Creator.
The file contains two columns: Column Name (with B2C.Fieldname path) and Data Type.
"""

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

def generate_sample():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Schema Fields"

    # --- Header styling ---
    header_font = Font(name="Calibri", bold=True, size=12, color="FFFFFF")
    header_fill = PatternFill(start_color="2B579A", end_color="2B579A", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center")
    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    # --- Headers ---
    headers = ["Column Name", "Data Type"]
    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border

    # --- Sample B2C data ---
    fields = [
        # Personal Info
        ("B2C.firstName",            "string"),
        ("B2C.lastName",             "string"),
        ("B2C.emailAddress",         "string"),
        ("B2C.phoneNumber",          "string"),
        ("B2C.dateOfBirth",          "date"),
        ("B2C.gender",               "string"),
        # Address
        ("B2C.address.street",       "string"),
        ("B2C.address.city",         "string"),
        ("B2C.address.state",        "string"),
        ("B2C.address.postalCode",   "string"),
        ("B2C.address.country",      "string"),
        # Loyalty / Account
        ("B2C.loyaltyId",            "string"),
        ("B2C.loyaltyTier",          "string"),
        ("B2C.loyaltyPoints",        "integer"),
        ("B2C.accountCreationDate",  "datetime"),
        # Purchase
        ("B2C.lastPurchaseDate",     "datetime"),
        ("B2C.totalSpend",           "number"),
        ("B2C.totalOrders",          "integer"),
        ("B2C.preferredCategory",    "string"),
        ("B2C.averageOrderValue",    "number"),
        # Digital / Consent
        ("B2C.emailOptIn",           "boolean"),
        ("B2C.smsOptIn",             "boolean"),
        ("B2C.preferredChannel",     "string"),
        ("B2C.lastLoginDate",        "datetime"),
        ("B2C.deviceType",           "string"),
    ]

    data_font = Font(name="Calibri", size=11)
    data_alignment = Alignment(horizontal="left", vertical="center")

    for row_idx, (col_name, dtype) in enumerate(fields, 2):
        for col_idx, value in enumerate([col_name, dtype], 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.font = data_font
            cell.alignment = data_alignment
            cell.border = thin_border

    # --- Column widths ---
    ws.column_dimensions["A"].width = 35
    ws.column_dimensions["B"].width = 18

    # --- Freeze header row ---
    ws.freeze_panes = "A2"

    output_path = "sample_schema_template.xlsx"
    wb.save(output_path)
    print(f"[OK] Sample file created: {output_path}")
    return output_path


if __name__ == "__main__":
    generate_sample()
