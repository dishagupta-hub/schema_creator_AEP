"""
Generate an Excel schema file for CRM/Contact Center columns.
Two columns: Column Name and Data Type.
"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side


def generate():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Schema Fields"

    # Styling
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
        ("webCRM.id",                          "string"),
        ("webCRM.activityId",                  "string"),
        ("webCRM.contactDate",                 "datetime"),
        ("webCRM.interactionType",             "string"),
        ("webCRM.durationMin",                 "integer"),
        ("webCRM.phoneCallId",                 "string"),
        ("webCRM.chatId",                      "string"),
        ("webCRM.encryptedPhone",              "string"),
        ("webCRM.email",                       "string"),
        ("webCRM.country",                     "string"),
        ("webCRM.region",                      "string"),
        ("webCRM.customerName",                "string"),
        ("webCRM.repId",                       "string"),
        ("webCRM.industry",                    "string"),
        ("webCRM.orderId",                     "string"),
        ("webCRM.orderDate",                   "datetime"),
        ("webCRM.productOrdered",              "string"),
        ("webCRM.reachOutReason",              "string"),
        ("webCRM.subReason",                   "string"),
        ("webCRM.resolutionProvided",          "string"),
        ("webCRM.orderPlacedBy",               "string"),
        ("webCRM.callStatus",                  "string"),
        ("webCRM.callDropReason",              "string"),
        ("webCRM.lastWebPageBeforeContact",    "string"),
        ("webCRM.language",                    "string"),
        ("webCRM.csatScore",                   "integer"),
        ("webCRM.npsScore",                    "integer"),
        ("webCRM.customerSentiment",           "string"),
        ("webCRM.firstCallResolution",         "boolean"),
        ("webCRM.queueWaitTimeSec",            "integer"),
        ("webCRM.ticketPriority",              "string"),
        ("webCRM.followUpRequired",            "boolean"),
        ("webCRM.preferredContactChannel",     "string"),
        ("webCRM.previousInteractionsCount",   "integer"),
        ("webCRM.chatBotHandled",              "boolean"),
        ("webCRM.transferCount",               "integer"),
    ]

    data_font = Font(name="Calibri", size=11)
    data_align = Alignment(horizontal="left", vertical="center")
    for row, (col_name, dtype) in enumerate(fields, 2):
        for col, val in enumerate([col_name, dtype], 1):
            c = ws.cell(row=row, column=col, value=val)
            c.font, c.alignment, c.border = data_font, data_align, border

    ws.column_dimensions["A"].width = 42
    ws.column_dimensions["B"].width = 16
    ws.freeze_panes = "A2"

    out = "crm_schema_template.xlsx"
    wb.save(out)
    print(f"[OK] Created: {out}")


if __name__ == "__main__":
    generate()
