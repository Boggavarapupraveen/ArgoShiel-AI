from pathlib import Path
from typing import Any, Dict, Optional
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image as RLImage, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from ..models.models import DetectionSession, User

PRIMARY = colors.HexColor("#166534")
LIGHT_BG = colors.HexColor("#F0F7F1")
ALT_BG = colors.HexColor("#F8FAF7")
BORDER = colors.HexColor("#CBD5E1")
AMBER_BG = colors.HexColor("#FFFBEB")
AMBER_BORDER = colors.HexColor("#F59E0B")
INK = colors.HexColor("#14281D")

LABELS: Dict[str, Dict[str, str]] = {
    "en": {
        "title": "AgroShield AI — Crop Pest Detection Report",
        "tagline": "Detect Smart. Protect Crops. Grow Better.",
        "meta_heading": "1. Detection Summary",
        "session_id": "Session ID",
        "user": "User",
        "timestamp": "Timestamp",
        "crop": "Crop Type",
        "decision": "Decision State",
        "model": "Model Version",
        "latency": "Inference Latency",
        "insects": "Insects Detected",
        "explanation": "Decision Explanation",
        "images_heading": "2. Visual Evidence",
        "orig_img": "Original Uploaded Image",
        "ann_img": "Annotated Detection Image",
        "objects_heading": "3. Detection Metrics & Damage Estimation",
        "severity_label": "Estimated Damage / Severity",
        "quality_label": "Image Quality (Laplacian Score)",
        "details_heading": "4. Pest / Disease Details",
        "candidate_note": "(Closest Match — Confirm Identification)",
        "identification": "Identification",
        "lifecycle": "Life Cycle",
        "damage": "Typical Damage",
        "symptoms": "Symptoms",
        "monitoring": "Monitoring",
        "etl": "Economic Threshold (ETL)",
        "ipm_heading": "5. Integrated Pest Management (IPM) Solution",
        "preventive": "Preventive Measures",
        "biological": "Biological Control (First Priority)",
        "cultural": "Cultural Control",
        "mechanical": "Mechanical Control",
        "pros_cons_heading": "6. Advantages & Disadvantages Comparison",
        "bio_ipm": "Biological & IPM Solution",
        "chem_spray": "Chemical Spray (Last Resort)",
        "advantages": "Advantages",
        "disadvantages": "Disadvantages",
        "chem_status": "7. Chemical Spray Safety Status",
        "source": "Source Reference",
        "disclaimer_title": "Safety & IPM Disclaimer",
        "disclaimer": (
            "AgroShield AI follows Integrated Pest Management (IPM) principles. Chemical recommendations are disabled "
            "for unknown, beneficial, or uncertain detections. Always verify crop, pest, Economic Threshold Level (ETL), "
            "and CIB&RC label instructions with a qualified agricultural officer before applying any pesticide."
        ),
    },
    "hi": {
        "title": "AgroShield AI — फसल कीट पहचान रिपोर्ट",
        "tagline": "स्मार्ट पहचान। फसल सुरक्षा। बेहतर उपज।",
        "meta_heading": "1. पहचान सारांश",
        "session_id": "सत्र आईडी",
        "user": "उपयोगकर्ता",
        "timestamp": "समय",
        "crop": "फसल का प्रकार",
        "decision": "निर्णय स्थिति",
        "model": "मॉडल संस्करण",
        "latency": "प्रोसेसिंग समय",
        "insects": "पहचाने गए कीट",
        "explanation": "निर्णय व्याख्या",
        "images_heading": "2. दृश्य साक्ष्य",
        "orig_img": "मूल अपलोड छवि",
        "ann_img": "चिह्नित पहचान छवि",
        "objects_heading": "3. पहचान मेट्रिक्स",
        "details_heading": "4. कीट / रोग विवरण",
        "candidate_note": "(निकटतम मिलान — पहचान की पुष्टि आवश्यक)",
        "identification": "पहचान लक्षण",
        "lifecycle": "जीवन चक्र",
        "damage": "नुकसान",
        "symptoms": "लक्षण",
        "monitoring": "निगरानी",
        "etl": "आर्थिक सीमा स्तर (ETL)",
        "ipm_heading": "5. एकीकृत कीट प्रबंधन (IPM) समाधान",
        "preventive": "रोकथाम के उपाय",
        "biological": "जैविक नियंत्रण (प्रथम प्राथमिकता)",
        "cultural": "कृषिगत नियंत्रण",
        "mechanical": "यांत्रिक नियंत्रण",
        "pros_cons_heading": "6. लाभ और हानियाँ तुलना",
        "bio_ipm": "जैविक एवं IPM समाधान",
        "chem_spray": "रासायनिक छिड़काव (अंतिम विकल्प)",
        "advantages": "लाभ",
        "disadvantages": "हानियाँ",
        "chem_status": "7. रासायनिक छिड़काव सुरक्षा स्थिति",
        "source": "संदर्भ स्रोत",
        "disclaimer_title": "सुरक्षा एवं IPM सूचना",
        "disclaimer": (
            "AgroShield AI एकीकृत कीट प्रबंधन (IPM) सिद्धांतों का पालन करता है। अज्ञात, लाभकारी या अनिश्चित कीटों के लिए "
            "रासायनिक कीटनाशक की सलाह बंद रहती है। किसी भी कीटनाशक के उपयोग से पहले कृषि अधिकारी से फसल, कीट, ETL और "
            "CIB&RC लेबल की पुष्टि अवश्य करें।"
        ),
    },
    "te": {
        "title": "AgroShield AI — పంట పురుగుల గుర్తింపు నివేదిక",
        "tagline": "స్మార్ట్ గుర్తింపు. పంట రక్షణ. మెరుగైన దిగుబడి.",
        "meta_heading": "1. గుర్తింపు సారాంశం",
        "session_id": "సెషన్ ఐడి",
        "user": "వినియోగదారు",
        "timestamp": "సమయం",
        "crop": "పంట రకం",
        "decision": "నిర్ణయ స్థితి",
        "model": "మోడల్ వెర్షన్",
        "latency": "ప్రాసెసింగ్ సమయం",
        "insects": "గుర్తించిన పురుగులు",
        "explanation": "నిర్ణయ వివరణ",
        "images_heading": "2. దృశ్య ఆధారాలు",
        "orig_img": "అప్‌లోడ్ చేసిన అసలు చిత్రం",
        "ann_img": "గుర్తించిన చిత్రం",
        "objects_heading": "3. గుర్తింపు కొలతలు",
        "details_heading": "4. పురుగు / తెగులు పూర్తి వివరాలు",
        "candidate_note": "(దగ్గరి సరిపోలిక — గుర్తింపును నిర్ధారించుకోండి)",
        "identification": "గుర్తింపు లక్షణాలు",
        "lifecycle": "జీవిత చక్రం",
        "damage": "నష్టం",
        "symptoms": "లక్షణాలు",
        "monitoring": "పర్యవేక్షణ",
        "etl": "ఆర్థిక నష్ట స్థాయి (ETL)",
        "ipm_heading": "5. సమగ్ర సస్యరక్షణ (IPM) పరిష్కారాలు",
        "preventive": "నివారణ చర్యలు",
        "biological": "జీవ నియంత్రణ (మొదటి ప్రాధాన్యత)",
        "cultural": "వ్యవసాయ పద్ధతులు",
        "mechanical": "యాంత్రిక నియంత్రణ",
        "pros_cons_heading": "6. ప్రయోజనాలు & నష్టాలు పోలిక",
        "bio_ipm": "జీవ & IPM పరిష్కారం",
        "chem_spray": "రసాయన స్ప్రే (చివరి ప్రత్యామ్నాయం)",
        "advantages": "ప్రయోజనాలు",
        "disadvantages": "నష్టాలు",
        "chem_status": "7. రసాయన స్ప్రే భద్రతా స్థితి",
        "source": "ఆధార మూలం",
        "disclaimer_title": "భద్రత & IPM గమనిక",
        "disclaimer": (
            "AgroShield AI సమగ్ర సస్యరక్షణ (IPM) నియమాలను పాటిస్తుంది. గుర్తుతెలియని, మిత్రపురుగులు లేదా అనిశ్చిత పురుగులకు "
            "రసాయన మందుల సూచన ఇవ్వదు. ఏదైనా రసాయనం వాడే ముందు వ్యవసాయ అధికారిని సంప్రదించి పంట, పురుగు, ETL మరియు "
            "CIB&RC లేబుల్ వివరాలను తప్పనిసరిగా నిర్ధారించుకోండి."
        ),
    },
}


def _get_unicode_font() -> str:
    nirmala = Path(r"C:\Windows\Fonts\Nirmala.ttc")
    if nirmala.exists():
        if "NirmalaUI" not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont("NirmalaUI", str(nirmala), subfontIndex=0))
        return "NirmalaUI"
    return "Helvetica"


def generate_detection_pdf(
    session: DetectionSession,
    user: User,
    output_path: Path,
    lang: str = "en",
    recommendation: Optional[Dict[str, Any]] = None,
) -> Path:
    L = LABELS.get(lang, LABELS["en"])
    font = _get_unicode_font()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        leftMargin=36,
        rightMargin=36,
        topMargin=32,
        bottomMargin=32,
    )
    base = getSampleStyleSheet()
    banner_title = ParagraphStyle("BannerTitle", parent=base["Title"], fontName=font, fontSize=15, textColor=colors.white, leading=19)
    banner_sub = ParagraphStyle("BannerSub", parent=base["BodyText"], fontName=font, fontSize=9, textColor=colors.HexColor("#DCFCE7"))
    h2 = ParagraphStyle("H2P", parent=base["Heading2"], fontName=font, fontSize=11, textColor=PRIMARY, spaceBefore=8, spaceAfter=4)
    cell = ParagraphStyle("CellP", parent=base["BodyText"], fontName=font, fontSize=8.5, leading=12, textColor=INK)
    cell_bold = ParagraphStyle("CellBoldP", parent=cell, fontName=font, textColor=INK)
    hdr_cell = ParagraphStyle("HdrCellP", parent=cell, fontName=font, textColor=colors.white, fontSize=8.5)
    small = ParagraphStyle("SmallP", parent=cell, fontSize=7.5, textColor=colors.HexColor("#64748B"))

    el = []
    width = 523  # A4 usable width (595 - 72)

    # Branded Header Banner Table
    banner = Table([[Paragraph(f"<b>{L['title']}</b><br/>", banner_title), Paragraph(L["tagline"], banner_sub)]], colWidths=[width * 0.68, width * 0.32])
    banner.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), PRIMARY),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                ("TOPPADDING", (0, 0), (-1, -1), 12),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
                ("LEFTPADDING", (0, 0), (-1, -1), 14),
                ("RIGHTPADDING", (0, 0), (-1, -1), 14),
                ("ROUNDEDCORNERS", [6, 6, 6, 6]),
            ]
        )
    )
    el.append(banner)
    el.append(Spacer(1, 10))

    # 1. Summary Metadata Table (2x4 compact grid)
    el.append(Paragraph(L["meta_heading"], h2))
    meta_rows = [
        [Paragraph(f"<b>{L['session_id']}</b>", cell), Paragraph(str(session.id), cell), Paragraph(f"<b>{L['crop']}</b>", cell), Paragraph(session.crop_type or "Not specified", cell)],
        [Paragraph(f"<b>{L['user']}</b>", cell), Paragraph(f"{user.full_name} ({user.role})", cell), Paragraph(f"<b>{L['decision']}</b>", cell), Paragraph(session.decision_state, cell)],
        [Paragraph(f"<b>{L['timestamp']}</b>", cell), Paragraph(session.created_at.strftime("%Y-%m-%d %H:%M UTC"), cell), Paragraph(f"<b>{L['latency']}</b>", cell), Paragraph(f"{session.inference_latency_ms} ms", cell)],
        [Paragraph(f"<b>{L['model']}</b>", cell), Paragraph(session.model_version, cell), Paragraph(f"<b>{L['insects']}</b>", cell), Paragraph(str(session.insect_count), cell)],
    ]
    mt = Table(meta_rows, colWidths=[width * 0.19, width * 0.31, width * 0.19, width * 0.31])
    mt.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), font),
                ("BACKGROUND", (0, 0), (0, -1), LIGHT_BG),
                ("BACKGROUND", (2, 0), (2, -1), LIGHT_BG),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    el.append(mt)
    el.append(Spacer(1, 6))

    # Explanation Box Table
    exp_tbl = Table([[Paragraph(f"<b>{L['explanation']}:</b> {session.explanation}", cell)]], colWidths=[width])
    exp_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), ALT_BG),
                ("BOX", (0, 0), (-1, -1), 0.75, PRIMARY),
                ("PADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    el.append(exp_tbl)
    el.append(Spacer(1, 8))

    # 2. Visual Evidence Side-by-Side Table
    orig_exists = session.original_image_path and Path(session.original_image_path).exists()
    ann_exists = session.annotated_image_path and Path(session.annotated_image_path).exists()
    if orig_exists or ann_exists:
        el.append(Paragraph(L["images_heading"], h2))
        left_img = RLImage(session.original_image_path, width=220, height=150) if orig_exists else Paragraph("-", cell)
        right_img = RLImage(session.annotated_image_path, width=220, height=150) if ann_exists else Paragraph("-", cell)
        img_tbl = Table(
            [
                [Paragraph(f"<b>{L['orig_img']}</b>", hdr_cell), Paragraph(f"<b>{L['ann_img']}</b>", hdr_cell)],
                [left_img, right_img],
            ],
            colWidths=[width / 2, width / 2],
        )
        img_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                    ("PADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        el.append(img_tbl)
        el.append(Spacer(1, 8))

    # 3. Detected Objects Metrics Table
    if session.objects:
        el.append(Paragraph(L["objects_heading"], h2))
        obj_rows = [[
            Paragraph("<b>Label</b>", hdr_cell),
            Paragraph("<b>Scientific Name</b>", hdr_cell),
            Paragraph("<b>State</b>", hdr_cell),
            Paragraph("<b>Confidence</b>", hdr_cell),
            Paragraph("<b>Unknown Score</b>", hdr_cell),
            Paragraph("<b>Feature Dist.</b>", hdr_cell),
        ]]
        for o in session.objects:
            obj_rows.append([
                Paragraph(o.label, cell),
                Paragraph(o.scientific_name or "-", cell),
                Paragraph(o.decision_state, cell),
                Paragraph(f"{o.confidence * 100:.1f}%", cell),
                Paragraph(f"{o.unknown_score:.3f}", cell),
                Paragraph(f"{o.feature_distance:.3f}" if o.feature_distance is not None else "N/A", cell),
            ])
        ot = Table(obj_rows, colWidths=[width * 0.21, width * 0.22, width * 0.20, width * 0.12, width * 0.13, width * 0.12])
        ot.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, ALT_BG]),
                    ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("PADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        el.append(ot)
        el.append(Spacer(1, 6))

        # Damage / Severity & Image Quality Table
        from .blur_detection import calculate_blur_score
        from .severity import estimate_severity
        import cv2
        if orig_exists:
            raw_im = cv2.imread(session.original_image_path)
            if raw_im is not None:
                qual = calculate_blur_score(raw_im)
                sev = estimate_severity(
                    len(session.objects),
                    [[o.bbox_x1, o.bbox_y1, o.bbox_x2, o.bbox_y2] for o in session.objects],
                    raw_im.shape,
                )
                dq_tbl = Table(
                    [
                        [
                            Paragraph(f"<b>{L.get('severity_label', 'Estimated Damage / Severity')}</b>", cell_bold),
                            Paragraph(f"<b>{sev['level']}</b> — {sev['relative_area_pct']}% area coverage ({sev['insect_count']} insect(s)). {sev['basis']}", cell),
                        ],
                        [
                            Paragraph(f"<b>{L.get('quality_label', 'Image Quality (Laplacian)')}</b>", cell_bold),
                            Paragraph(f"<b>{qual['quality_status']}</b> — score: {qual['blur_score']}", cell),
                        ],
                    ],
                    colWidths=[width * 0.30, width * 0.70],
                )
                dq_tbl.setStyle(
                    TableStyle(
                        [
                            ("BACKGROUND", (0, 0), (0, -1), LIGHT_BG),
                            ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                            ("PADDING", (0, 0), (-1, -1), 5),
                        ]
                    )
                )
                el.append(dq_tbl)
        el.append(Spacer(1, 8))

    # 4. Full Pest Details Table + 5. IPM Solution Table + 6. Pros/Cons Comparison Table
    ipm = recommendation.get("ipm_recommendations") if recommendation else None
    if ipm:
        title_str = f"{L['details_heading']} — {ipm.get('pest_common_name', '')} ({ipm.get('scientific_name', '')})"
        if ipm.get("is_uncertain_candidate"):
            title_str += f" {L['candidate_note']}"
        el.append(Paragraph(title_str, h2))

        detail_rows = []
        for k, f in [
            ("identification", "identification_characteristics"),
            ("lifecycle", "life_cycle"),
            ("damage", "typical_damage"),
            ("symptoms", "symptoms"),
            ("monitoring", "monitoring_techniques"),
            ("etl", "economic_threshold"),
        ]:
            val = ipm.get(f)
            if val:
                detail_rows.append([Paragraph(f"<b>{L[k]}</b>", cell_bold), Paragraph(str(val), cell)])
        if detail_rows:
            dt = Table(detail_rows, colWidths=[width * 0.28, width * 0.72])
            dt.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (0, -1), LIGHT_BG),
                        ("ROWBACKGROUNDS", (1, 0), (1, -1), [colors.white, ALT_BG]),
                        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("PADDING", (0, 0), (-1, -1), 5),
                    ]
                )
            )
            el.append(dt)
            el.append(Spacer(1, 8))

        el.append(Paragraph(L["ipm_heading"], h2))
        ipm_rows = []
        for k, f in [
            ("preventive", "preventive_measures"),
            ("biological", "biological_control"),
            ("cultural", "cultural_control"),
            ("mechanical", "mechanical_control"),
        ]:
            vals = ipm.get(f) or []
            if vals:
                ipm_rows.append([Paragraph(f"<b>{L[k]}</b>", cell_bold), Paragraph("• " + "<br/>• ".join(vals), cell)])
        if ipm_rows:
            it = Table(ipm_rows, colWidths=[width * 0.28, width * 0.72])
            it.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (0, -1), LIGHT_BG),
                        ("ROWBACKGROUNDS", (1, 0), (1, -1), [colors.white, ALT_BG]),
                        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("PADDING", (0, 0), (-1, -1), 5),
                    ]
                )
            )
            el.append(it)
            el.append(Spacer(1, 8))

        adv_dis = ipm.get("advantages_disadvantages")
        if adv_dis:
            el.append(Paragraph(L["pros_cons_heading"], h2))
            bio = adv_dis.get("biological_ipm", {})
            chem = adv_dis.get("chemical_spray", {})
            pc_rows = [
                [Paragraph("", hdr_cell), Paragraph(f"<b>{L['bio_ipm']}</b>", hdr_cell), Paragraph(f"<b>{L['chem_spray']}</b>", hdr_cell)],
                [
                    Paragraph(f"<b>{L['advantages']}</b>", cell_bold),
                    Paragraph("• " + "<br/>• ".join(bio.get("advantages", [])), cell),
                    Paragraph("• " + "<br/>• ".join(chem.get("advantages", [])), cell),
                ],
                [
                    Paragraph(f"<b>{L['disadvantages']}</b>", cell_bold),
                    Paragraph("• " + "<br/>• ".join(bio.get("disadvantages", [])), cell),
                    Paragraph("• " + "<br/>• ".join(chem.get("disadvantages", [])), cell),
                ],
            ]
            pct = Table(pc_rows, colWidths=[width * 0.18, width * 0.41, width * 0.41])
            pct.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
                        ("BACKGROUND", (0, 1), (0, -1), LIGHT_BG),
                        ("ROWBACKGROUNDS", (1, 1), (-1, -1), [colors.white, ALT_BG]),
                        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("PADDING", (0, 0), (-1, -1), 5),
                    ]
                )
            )
            el.append(pct)
            el.append(Spacer(1, 6))

        el.append(Paragraph(f"<b>{L['source']}:</b> {ipm.get('source_reference', '')}", small))

    # 7. Chemical Spray Safety Box
    if recommendation:
        el.append(Paragraph(L["chem_status"], h2))
        st_tbl = Table([[Paragraph(recommendation.get("safety_notice", ""), cell)]], colWidths=[width])
        st_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), AMBER_BG),
                    ("BOX", (0, 0), (-1, -1), 0.9, AMBER_BORDER),
                    ("PADDING", (0, 0), (-1, -1), 7),
                ]
            )
        )
        el.append(st_tbl)

    el.append(Spacer(1, 8))
    el.append(Paragraph(f"<b>{L['disclaimer_title']}:</b> {L['disclaimer']}", small))

    doc.build(el)
    return output_path
