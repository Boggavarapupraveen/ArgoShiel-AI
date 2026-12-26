import re
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ...core.database import get_db
from ...models.models import PestClass, PesticideProduct, ProductRegistration
from ...schemas.schemas import RecommendationRequest

router = APIRouter(tags=["Management & Products"])


def _clean_candidate_name(name: str) -> str:
    """Strip wrapper text like 'Uncertain (Green Leafhopper)' -> 'Green Leafhopper'."""
    m = re.match(r"^Uncertain\s*\((.+)\)$", name.strip(), flags=re.IGNORECASE)
    return m.group(1).strip() if m else name.strip()


def _build_ipm_details(pest: PestClass, is_uncertain: bool = False) -> dict:
    rec = pest.recommendations[0] if pest.recommendations else None
    info = pest.info
    return {
        "pest_common_name": pest.common_name,
        "scientific_name": pest.scientific_name,
        "is_uncertain_candidate": is_uncertain,
        "affected_crops": info.affected_crops if info else [],
        "identification_characteristics": info.identification_characteristics if info else "",
        "life_cycle": info.life_cycle if info else "",
        "typical_damage": info.typical_damage if info else "",
        "symptoms": info.symptoms if info else "",
        "monitoring_techniques": info.monitoring_techniques if info else "",
        "economic_threshold": info.economic_threshold if info else None,
        "preventive_measures": rec.preventive_measures if rec else [],
        "cultural_control": rec.cultural_control if rec else [],
        "mechanical_control": rec.mechanical_control if rec else [],
        "biological_control": rec.biological_control if rec else [],
        "chemical_control_notes": (
            "Chemical spray requires confirmed identification by an agricultural officer first."
            if is_uncertain
            else (rec.chemical_control_notes if rec else None)
        ),
        "source_reference": rec.source_reference if rec else "ICAR / NIPHM IPM",
        "advantages_disadvantages": {
            "biological_ipm": {
                "advantages": [
                    "Safe for beneficial predators (ladybirds, spiders) and pollinators (honeybees).",
                    "Low cost, minimal chemical residue on food grains/produce, and no Pre-Harvest Interval hazard.",
                    "Reduces long-term pest resistance and protects soil and water health.",
                ],
                "disadvantages": [
                    "Slower visible knockdown compared to synthetic chemical sprays.",
                    "Requires regular field scouting and early-stage intervention before heavy outbreak.",
                    "Effectiveness can vary with weather (sunlight, rain, humidity).",
                ],
            },
            "chemical_spray": {
                "advantages": [
                    "Faster reduction of pest numbers when Economic Threshold Level (ETL) is exceeded.",
                    "Useful as a last-resort emergency control during severe outbreaks.",
                ],
                "disadvantages": [
                    "Can harm beneficial insects, honeybees, fish, and soil organisms if misused.",
                    "Risk of chemical residue (must strictly follow Pre-Harvest Interval / PHI and PPE).",
                    "Repeated spraying causes pest resistance, resurgence, and higher input costs.",
                ],
            },
        },
    }


@router.post("/recommendations")
def get_recommendations(payload: RecommendationRequest, db: Session = Depends(get_db)):
    clean_name = _clean_candidate_name(payload.pest_common_name)

    # Strict safety gate: never recommend chemical products for unknown/uncertain/no_insect
    if payload.decision_state in ("unknown_insect", "no_insect_detected"):
        return {
            "chemical_allowed": False,
            "safety_notice": (
                "Unknown or uncertain insect detected. This insect could be an unseen pest or a beneficial species. "
                "Chemical treatment is not recommended without further identification."
            ),
            "ipm_recommendations": {
                "pest_common_name": "Unknown / Unverified Insect" if payload.decision_state == "unknown_insect" else "No Insect Detected",
                "scientific_name": "Pending Expert Identification",
                "is_uncertain_candidate": True,
                "affected_crops": [payload.crop_name] if payload.crop_name else [],
                "identification_characteristics": "Could not be matched confidently to a trained pest class.",
                "life_cycle": "Pending confirmed identification by an agricultural expert.",
                "typical_damage": "Cannot confirm pest-specific damage from an unknown insect. Scout surrounding plants for leaf holes, curling, honeydew, or hopper burn.",
                "symptoms": "Observe whether leaves show chewing, sucking/yellowing, or wilting symptoms before taking action.",
                "monitoring_techniques": "Use yellow/blue sticky traps and pheromone traps; inspect 20 random plants per acre early in the morning.",
                "economic_threshold": "Do not apply chemical sprays until an agricultural officer confirms the pest exceeds ETL.",
                "preventive_measures": [
                    "Keep field bunds free of weed hosts",
                    "Install light traps or sticky traps for continuous monitoring",
                    "Maintain balanced nitrogen fertilizer and proper plant spacing",
                ],
                "cultural_control": [
                    "Retake a clearer close-up photo in natural daylight",
                    "Inspect undersides of leaves and stems for egg masses or early larvae",
                ],
                "mechanical_control": [
                    "Hand-pick visible unknown larvae/beetles into a container for expert review",
                    "Prune isolated heavily damaged leaves if present",
                ],
                "biological_control": [
                    "Conserve beneficial predators (ladybird beetles, spiders, mirid bugs, honeybees)",
                    "Avoid broad-spectrum chemical sprays until species is confirmed",
                ],
                "chemical_control_notes": "Chemical spray strictly disabled for unknown/unverified insects. Request Expert Review below.",
                "source_reference": "ICAR-NBAIR & NIPHM Safe IPM Protocol",
                "advantages_disadvantages": {
                    "biological_ipm": {
                        "advantages": [
                            "Protects beneficial pollinators (honeybees) and natural predators.",
                            "Zero chemical residue risk on crops, soil, or water.",
                            "Safe to apply immediately while awaiting expert confirmation.",
                        ],
                        "disadvantages": [
                            "Does not rapidly eliminate heavy confirmed pest outbreaks.",
                            "Requires regular field scouting and photo monitoring.",
                        ],
                    },
                    "chemical_spray": {
                        "advantages": [
                            "Effective ONLY after the exact pest species and Economic Threshold (ETL) are confirmed.",
                        ],
                        "disadvantages": [
                            "Spraying blindly on an unknown insect can kill beneficial species and pollinators.",
                            "Wastes money and accelerates pest resistance.",
                            "Creates unnecessary chemical residue and safety hazards.",
                        ],
                    },
                },
            },
            "verified_products": [],
        }

    pest = db.query(PestClass).filter(PestClass.common_name.ilike(clean_name)).first()

    if payload.decision_state == "uncertain_detection":
        return {
            "chemical_allowed": False,
            "safety_notice": (
                "Uncertain detection — showing closest-match reference details for comparison only. "
                "Chemical spray is NOT recommended until confirmed by an agricultural expert."
            ),
            "ipm_recommendations": _build_ipm_details(pest, is_uncertain=True) if pest else None,
            "verified_products": [],
        }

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
            "ipm_recommendations": _build_ipm_details(pest, is_uncertain=False),
            "verified_products": [],
        }

    ipm = _build_ipm_details(pest, is_uncertain=False)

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
