from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

out = Path(r"D:\CMHP_NEW\output\pdf\demo_invoice_04_purchase_replacement.pdf")
s = getSampleStyleSheet()
s.add(ParagraphStyle(name="Brand", parent=s["Normal"], fontName="Helvetica-Bold", fontSize=15,
    leading=18, textColor=colors.HexColor("#17324d"), alignment=TA_CENTER))
s.add(ParagraphStyle(name="Demo", parent=s["Normal"], fontName="Helvetica-Bold", fontSize=10,
    leading=13, textColor=colors.HexColor("#a52828"), alignment=TA_CENTER))
s.add(ParagraphStyle(name="PurchaseTitle", parent=s["Heading1"], fontSize=16, leading=20,
    textColor=colors.HexColor("#17324d"), alignment=TA_CENTER))
s.add(ParagraphStyle(name="Txt", parent=s["Normal"], fontSize=9, leading=14,
    textColor=colors.HexColor("#17324d")))
s.add(ParagraphStyle(name="Right", parent=s["Normal"], fontName="Helvetica-Bold", fontSize=9,
    leading=12, alignment=TA_RIGHT, textColor=colors.HexColor("#17324d")))

doc = SimpleDocTemplate(str(out), pagesize=A4, rightMargin=18*mm, leftMargin=18*mm,
    topMargin=15*mm, bottomMargin=15*mm, title="Demo purchase bill replacement")
story = [
    Paragraph("CMHP DEMO DOCUMENT", s["Brand"]),
    Spacer(1, 3*mm),
    Paragraph("DEMO ONLY - NOT FOR COMMERCIAL USE", s["Demo"]),
    Paragraph("PURCHASE BILL", s["PurchaseTitle"]),
    Spacer(1, 6*mm),
    Paragraph("Invoice No: DEMO-PUR-007", s["Txt"]),
    Paragraph("Invoice Date: 02-12-2026", s["Txt"]),
    Paragraph("Supplier: ABC Pharma", s["Txt"]),
    Paragraph("Supplier GSTIN (SAMPLE): 24AAAAA0000A1Z5", s["Txt"]),
    Paragraph("Tax Treatment: LOCAL SUPPLY - CGST + SGST", s["Txt"]),
    Spacer(1, 6*mm),
]
rows = [
    ["Description", "Qty", "Unit", "Rate (Rs.)", "Disc %", "GST %", "Amount (Rs.)"],
    ["Corrugated Shipping Carton", "10", "NOS", "1,000.00", "10%", "12%", "10,080.00"],
]
table = Table(rows, colWidths=[48*mm, 14*mm, 15*mm, 25*mm, 16*mm, 16*mm, 34*mm], repeatRows=1)
table.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#eaf3fb")),
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"), ("FONTNAME", (0,1), (-1,-1), "Helvetica"),
    ("FONTSIZE", (0,0), (-1,-1), 8), ("TEXTCOLOR", (0,0), (-1,-1), colors.HexColor("#17324d")),
    ("ALIGN", (1,0), (-1,-1), "RIGHT"), ("ALIGN", (0,0), (0,-1), "LEFT"),
    ("BOX", (0,0), (-1,-1), 0.6, colors.HexColor("#c7d3df")),
    ("INNERGRID", (0,0), (-1,-1), 0.35, colors.HexColor("#c7d3df")),
    ("TOPPADDING", (0,0), (-1,-1), 10), ("BOTTOMPADDING", (0,0), (-1,-1), 10),
]))
story += [table, Spacer(1, 7*mm)]
summary = Table([
    ["Taxable Value", "Rs. 9,000.00"],
    ["CGST 6%", "Rs. 540.00"],
    ["SGST 6%", "Rs. 540.00"],
    ["Round Off", "Rs. 0.10"],
    [Paragraph("Grand Total", s["Right"]), Paragraph("Rs. 10,080.10", s["Right"])],
], colWidths=[105*mm, 55*mm], hAlign="RIGHT")
summary.setStyle(TableStyle([
    ("ALIGN", (1,0), (1,-1), "RIGHT"), ("LINEABOVE", (0,-1), (-1,-1), 1.2, colors.HexColor("#17324d")),
    ("BACKGROUND", (0,-1), (-1,-1), colors.HexColor("#eaf3fb")),
    ("FONTSIZE", (0,0), (-1,-1), 9), ("TEXTCOLOR", (0,0), (-1,-1), colors.HexColor("#17324d")),
    ("TOPPADDING", (0,0), (-1,-1), 5), ("BOTTOMPADDING", (0,0), (-1,-1), 5),
]))
story += [summary, Spacer(1, 12*mm),
    Paragraph("All names, GSTINs, quantities, and amounts are synthetic demo data.", s["Normal"]),
    Paragraph("Use only for OCR field testing. Do not use for accounting or tax claims.", s["Normal"])]
doc.build(story)
print(out)
