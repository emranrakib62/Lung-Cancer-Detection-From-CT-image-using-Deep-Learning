from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

DISCLAIMER = "This AI prediction is intended for research and computer-aided decision support only. It does not replace diagnosis by a qualified radiologist or medical specialist."

def build_prediction_pdf(p) -> bytes:
    buffer = BytesIO(); styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=18*mm, leftMargin=18*mm, topMargin=15*mm, bottomMargin=15*mm)
    case = p.scan.case; patient = case.patient if case else None; model = p.ai_model
    rows = [["Prediction ID", str(p.id)], ["Case Number", case.case_number if case else "N/A"], ["Patient Code", patient.patient_code if patient else "Anonymous"], ["Analysis Date", p.created_at.strftime("%Y-%m-%d %H:%M")], ["AI Model", model.model_name if model else "N/A"], ["Architecture", model.architecture if model else "N/A"], ["Predicted Classification", p.predicted_class], ["Confidence Score", f"{p.confidence_score*100:.2f}%"], ["Benign Probability", f"{p.benign_probability*100:.2f}%"], ["Malignant Probability", f"{p.malignant_probability*100:.2f}%"], ["Normal Probability", f"{p.normal_probability*100:.2f}%"], ["Inference Time", f"{p.inference_time_ms:.2f} ms"], ["Review Status", p.review_status], ["Review Note", p.review_note or "—"]]
    table = Table(rows, colWidths=[55*mm,105*mm]); table.setStyle(TableStyle([("GRID",(0,0),(-1,-1),.5,colors.grey),("BACKGROUND",(0,0),(0,-1),colors.HexColor("#e9f1fb")),("VALIGN",(0,0),(-1,-1),"TOP"),("FONTSIZE",(0,0),(-1,-1),9)]))
    doc.build([Paragraph("LungAI CT Classification Report", styles["Title"]), Spacer(1,8), table, Spacer(1,12), Paragraph(DISCLAIMER, styles["BodyText"]), Spacer(1,8), Paragraph("AI-assisted classification result. Not a substitute for professional medical diagnosis.", styles["Italic"])])
    return buffer.getvalue()
