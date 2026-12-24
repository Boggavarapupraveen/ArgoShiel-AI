from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Image as RLImage, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from ..models.models import DetectionSession, User


def generate_detection_pdf(session: DetectionSession, user: User, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(output_path), pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("AgroShield AI — Crop Pest Detection Report", styles["Title"]))
    elements.append(Paragraph("Detect Smart. Protect Crops. Grow Better.", styles["Italic"]))
    elements.append(Spacer(1, 12))

    meta = [
        ["Session ID", str(session.id)],
        ["User", f"{user.full_name} ({user.role})"],
        ["Timestamp", session.created_at.strftime("%Y-%m-%d %H:%M:%S UTC")],
        ["Crop / Stage", f"{session.crop_type or 'Not specified'} / {session.growth_stage or 'Not specified'}"],
        ["District", session.district or "Not specified"],
        ["Decision State", session.decision_state],
        ["Model Version", session.model_version],
        ["Demonstration Mode", "Yes (no trained weights loaded)" if session.is_demo_mode else "No"],
        ["Inference Latency", f"{session.inference_latency_ms} ms"],
        ["Insects Detected", str(session.insect_count)],
    ]
    t = Table(meta, colWidths=[150, 340])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F0F7F1")),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#14281D")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(t)
    elements.append(Spacer(1, 12))

    elements.append(Paragraph("Decision Explanation", styles["Heading2"]))
    elements.append(Paragraph(session.explanation, styles["BodyText"]))
    elements.append(Spacer(1, 12))

    if session.annotated_image_path and Path(session.annotated_image_path).exists():
        elements.append(Paragraph("Annotated Detection Image", styles["Heading2"]))
        elements.append(RLImage(session.annotated_image_path, width=320, height=220))
        elements.append(Spacer(1, 12))

    if session.objects:
        elements.append(Paragraph("Detected Objects", styles["Heading2"]))
        obj_rows = [["Label", "Scientific Name", "State", "Confidence", "Unknown Score", "Feature Dist."]]
        for o in session.objects:
            obj_rows.append(
                [
                    o.label,
                    o.scientific_name or "-",
                    o.decision_state,
                    f"{o.confidence:.2f}",
                    f"{o.unknown_score:.2f}",
                    f"{o.feature_distance:.2f}" if o.feature_distance is not None else "N/A",
                ]
            )
        ot = Table(obj_rows)
        ot.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#166534")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("PADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        elements.append(ot)
        elements.append(Spacer(1, 12))

    elements.append(Paragraph("Safety & IPM Disclaimer", styles["Heading3"]))
    elements.append(
        Paragraph(
            "AgroShield AI follows Integrated Pest Management (IPM) principles. Chemical recommendations are disabled for "
            "unknown, beneficial, or uncertain detections. Always verify crop, pest, Economic Threshold Level (ETL), and "
            "CIB&RC label instructions with a qualified agricultural officer before applying any pesticide.",
            styles["BodyText"],
        )
    )

    doc.build(elements)
    return output_path
