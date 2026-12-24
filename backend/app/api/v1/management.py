from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ...core.database import get_db
from ...models.models import PestClass, PesticideProduct, ProductRegistration
from ...schemas.schemas import RecommendationRequest

router = APIRouter(tags=["Management & Products"])


@router.post("/recommendations")
def get_recommendations(payload: RecommendationRequest, db: Session = Depends(get_db)):
    # Strict safety gate: never recommend chemical products for unknown/uncertain/beneficial insects
    if payload.decision_state in ("unknown_insect", "uncertain_detection", "no_insect_detected"):
        return {
            "chemical_allowed": False,
            "safety_notice": (
                "Unknown or uncertain insect detected. This insect could be an unseen pest or a beneficial species. "
                "Chemical treatment is not recommended without further identification."
            ),
            "ipm_recommendations": None,
            "verified_products": [],
        }

    pest = (
        db.query(PestClass)
        .filter(PestClass.common_name.ilike(payload.pest_common_name.strip()))
        .first()
    )
    if not pest:
        return {
            "chemical_allowed": False,
            "safety_notice": "Chemical recommendation requires confirmation from an agricultural expert.",
            "ipm_recommendations": None,
            "verified_products": [],
        }

    if pest.is_beneficial:
        return {
            "chemical_allowed": False,
            "safety_notice": f"{pest.common_name} is a beneficial species. Chemical treatment is strictly not recommended.",
            "ipm_recommendations": {
                "preventive_measures": pest.recommendations[0].preventive_measures if pest.recommendations else [],
                "biological_control": pest.recommendations[0].biological_control if pest.recommendations else [],
                "source_reference": pest.recommendations[0].source_reference if pest.recommendations else "",
            },
            "verified_products": [],
        }

    rec = pest.recommendations[0] if pest.recommendations else None
    ipm = {
        "pest_common_name": pest.common_name,
        "scientific_name": pest.scientific_name,
        "economic_threshold": pest.info.economic_threshold if pest.info else None,
        "preventive_measures": rec.preventive_measures if rec else [],
        "cultural_control": rec.cultural_control if rec else [],
        "mechanical_control": rec.mechanical_control if rec else [],
        "biological_control": rec.biological_control if rec else [],
        "chemical_control_notes": rec.chemical_control_notes if rec else None,
        "source_reference": rec.source_reference if rec else "ICAR / NIPHM IPM",
    }

    if not payload.crop_name:
        return {
            "chemical_allowed": False,
            "safety_notice": "Chemical recommendation requires confirmation from an agricultural expert (crop type not confirmed).",
            "ipm_recommendations": ipm,
            "verified_products": [],
        }

    regs = (
        db.query(ProductRegistration)
        .join(PesticideProduct)
        .filter(
            ProductRegistration.crop_name.ilike(payload.crop_name.strip()),
            ProductRegistration.pest_common_name.ilike(pest.common_name),
            ProductRegistration.is_active.is_(True),
            PesticideProduct.is_verified.is_(True),
            PesticideProduct.is_restricted.is_(False),
        )
        .all()
    )

    if not regs:
        return {
            "chemical_allowed": False,
            "safety_notice": (
                "Chemical recommendation requires confirmation from an agricultural expert. "
                "No admin-verified CIB&RC product label is currently seeded for this crop-pest pair."
            ),
            "ipm_recommendations": ipm,
            "verified_products": [],
        }

    products = [
        {
            "id": r.product.id,
            "product_name": r.product.product_name,
            "manufacturer": r.product.manufacturer,
            "active_ingredient": r.product.active_ingredient,
            "formulation": r.product.formulation,
            "registered_crop": r.crop_name,
            "registered_pest": r.pest_common_name,
            "label_directions": r.product.label_directions,
            "application_precautions": r.product.application_precautions,
            "ppe_required": r.product.ppe_required,
            "pre_harvest_interval_days": r.product.pre_harvest_interval_days,
            "re_entry_interval_hours": r.product.re_entry_interval_hours,
            "official_label_url": r.product.official_label_url,
            "source_verification_date": r.product.source_verification_date,
        }
        for r in regs
    ]

    return {
        "chemical_allowed": True,
        "safety_notice": "Prioritize non-chemical IPM first. Apply verified products only if Economic Threshold Level (ETL) is exceeded.",
        "ipm_recommendations": ipm,
        "verified_products": products,
    }


@router.get("/products/{product_id}")
def get_product(product_id: int, db: Session = Depends(get_db)):
    p = db.query(PesticideProduct).filter(PesticideProduct.id == product_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Verified pesticide product not found")
    return {
        "id": p.id,
        "product_name": p.product_name,
        "manufacturer": p.manufacturer,
        "active_ingredient": p.active_ingredient,
        "formulation": p.formulation,
        "label_directions": p.label_directions,
        "application_precautions": p.application_precautions,
        "ppe_required": p.ppe_required,
        "pre_harvest_interval_days": p.pre_harvest_interval_days,
        "re_entry_interval_hours": p.re_entry_interval_hours,
        "official_label_url": p.official_label_url,
        "source_verification_date": p.source_verification_date,
        "is_verified": p.is_verified,
    }
