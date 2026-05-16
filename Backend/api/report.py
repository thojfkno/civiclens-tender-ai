from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.units import cm
import io, sys, os, json
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'ml'))
from predict import get_explanation, get_all_tenders, _load

router = APIRouter()

def build_report(tender_id: str) -> bytes:
    _load()
    explain = get_explanation(tender_id)
    if not explain:
        raise ValueError(f"Tender {tender_id} not found")

    all_t = get_all_tenders()
    tender = next((t for t in all_t if t["tender_id"] == tender_id), {})

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
        topMargin=2*cm, bottomMargin=2*cm,
        leftMargin=2*cm, rightMargin=2*cm)

    styles = getSampleStyleSheet()
    elements = []

    # Header
    header_style = ParagraphStyle("header", fontSize=18, fontName="Helvetica-Bold",
        textColor=colors.HexColor("#1a1a2e"), spaceAfter=4)
    sub_style = ParagraphStyle("sub", fontSize=10, textColor=colors.grey, spaceAfter=2)
    elements.append(Paragraph("CivicLens", header_style))
    elements.append(Paragraph("AI-Powered Government Tender Anomaly Report", sub_style))
    elements.append(Paragraph(f"Generated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}", sub_style))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#e0e0e0")))
    elements.append(Spacer(1, 0.4*cm))

    # Risk badge
    score = explain["anomaly_score"]
    risk = explain["risk_level"]
    risk_color = colors.HexColor("#E24B4A") if risk == "High Risk" else \
                 colors.HexColor("#EF9F27") if risk == "Suspicious" else \
                 colors.HexColor("#27500A")

    elements.append(Paragraph(f"Tender ID: {tender_id}", ParagraphStyle("tid", fontSize=13, fontName="Helvetica-Bold", textColor=colors.HexColor("#1a1a2e"))))
    elements.append(Spacer(1, 0.3*cm))

    # Summary table
    summary_data = [
        ["Field", "Value"],
        ["Department", tender.get("department", "N/A")],
        ["State", tender.get("state", "N/A")],
        ["Category", tender.get("category", "N/A")],
        ["Estimated Value", f"₹{tender.get('estimated_value_lakhs', 'N/A')} Lakhs"],
        ["Number of Bidders", str(tender.get("num_bidders", "N/A"))],
        ["Anomaly Score", str(score)],
        ["Risk Level", risk],
    ]
    t = Table(summary_data, colWidths=[5*cm, 12*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a1a2e")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 10),
        ("BACKGROUND", (0,-1), (-1,-1), colors.HexColor("#FCEBEB" if risk=="High Risk" else "#FAEEDA" if risk=="Suspicious" else "#EAF3DE")),
        ("TEXTCOLOR", (0,-1), (-1,-1), risk_color),
        ("FONTNAME", (0,-1), (-1,-1), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0,1), (-1,-2), [colors.white, colors.HexColor("#f8f9fa")]),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#e0e0e0")),
        ("PADDING", (0,0), (-1,-1), 8),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 0.6*cm))

    # Risk factors
    elements.append(Paragraph("Top Risk Factors", ParagraphStyle("h2", fontSize=12, fontName="Helvetica-Bold", textColor=colors.HexColor("#1a1a2e"), spaceAfter=8)))
    factors = explain.get("top_reasons", [])
    factor_data = [["Feature", "Direction", "Impact"]]
    for r in factors:
        factor_data.append([
            r["feature"].replace("_", " ").title(),
            "▲ Increases Risk" if "increases" in r["direction"] else "▼ Reduces Risk",
            f"{abs(r['impact']):.4f}"
        ])
    ft = Table(factor_data, colWidths=[6*cm, 7*cm, 4*cm])
    ft.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a1a2e")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 10),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#f8f9fa")]),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#e0e0e0")),
        ("PADDING", (0,0), (-1,-1), 8),
    ]))
    elements.append(ft)
    elements.append(Spacer(1, 0.6*cm))

    # Raw features
    elements.append(Paragraph("Raw Feature Values", ParagraphStyle("h2", fontSize=12, fontName="Helvetica-Bold", textColor=colors.HexColor("#1a1a2e"), spaceAfter=8)))
    raw = explain.get("raw_features", {})
    raw_data = [["Feature", "Value"]] + [[k.replace("_"," ").title(), str(round(v,3))] for k,v in raw.items()]
    rt = Table(raw_data, colWidths=[9*cm, 8*cm])
    rt.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a1a2e")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 10),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#f8f9fa")]),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#e0e0e0")),
        ("PADDING", (0,0), (-1,-1), 8),
    ]))
    elements.append(rt)
    elements.append(Spacer(1, 0.6*cm))

    # Footer
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#e0e0e0")))
    elements.append(Spacer(1, 0.2*cm))
    elements.append(Paragraph("This report was generated automatically by CivicLens AI. For official use only.",
        ParagraphStyle("footer", fontSize=8, textColor=colors.grey)))

    doc.build(elements)
    buf.seek(0)
    return buf.read()

@router.get("/tenders/{tender_id}/report")
def download_report(tender_id: str):
    try:
        pdf = build_report(tender_id)
        return StreamingResponse(
            io.BytesIO(pdf),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=civiclens_{tender_id}.pdf"}
        )
    except ValueError as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail=str(e))
    