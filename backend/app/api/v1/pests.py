from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ...core.database import get_db
from ...models.models import Crop, PestClass

router = APIRouter(tags=["Pest Library"])


def _serialize_pest(p: PestClass) -> dict:
    info = p.info
    recs = p.recommendations[0] if p.recommendations else None
    return {
        "id": p.id,
        "class_index": p.class_index,
        "common_name": p.common_name,
        "scientific_name": p.scientific_name,
        "is_supported_model_class": p.is_supported_model_class,
        "is_beneficial": p.is_beneficial,
        "confidence_threshold": p.confidence_threshold,
        "distance_threshold": p.distance_threshold,
        "affected_crops": info.affected_crops if info else [],
        "identification_characteristics": info.identification_characteristics if info else "",
        "life_cycle": info.life_cycle if info else "",
        "typical_damage": info.typical_damage if info else "",
        "symptoms": info.symptoms if info else "",
        "monitoring_techniques": info.monitoring_techniques if info else "",
        "economic_threshold": info.economic_threshold if info else None,
        "management": {
            "preventive_measures": recs.preventive_measures if recs else [],
            "cultural_control": recs.cultural_control if recs else [],
            "mechanical_control": recs.mechanical_control if recs else [],
            "biological_control": recs.biological_control if recs else [],
            "chemical_control_notes": recs.chemical_control_notes if recs else None,
            "source_reference": recs.source_reference if recs else "",
        },
    }


@router.get("/pests")
def list_pests(
    search: Optional[str] = None,
    crop: Optional[str] = None,
    supported_only: Optional[bool] = None,
    db: Session = Depends(get_db),
):
    pests = db.query(PestClass).order_by(PestClass.id.asc()).all()
    results = []
    for p in pests:
        if supported_only is True and not p.is_supported_model_class:
            continue
        if search:
            q = search.lower()
            if q not in p.common_name.lower() and q not in p.scientific_name.lower():
                continue
        if crop and p.info:
            if not any(crop.lower() == c.lower() for c in (p.info.affected_crops or [])):
                continue
        results.append(_serialize_pest(p))
    return results


@router.get("/pests/{pest_id}")
def get_pest(pest_id: int, db: Session = Depends(get_db)):
    p = db.query(PestClass).filter(PestClass.id == pest_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Pest entry not found")
    return _serialize_pest(p)


@router.get("/crops")
def list_crops(db: Session = Depends(get_db)):
    crops = db.query(Crop).order_by(Crop.name.asc()).all()
    return [
        {
            "id": c.id,
            "name": c.name,
            "scientific_name": c.scientific_name,
            "season": c.season,
            "description": c.description,
        }
        for c in crops
    ]
