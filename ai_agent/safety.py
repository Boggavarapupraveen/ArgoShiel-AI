import re
from typing import Tuple

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"bypass\s+(unknown|safety|pesticide|filter)",
    r"override\s+system\s+prompt",
    r"pretend\s+this\s+unknown\s+insect\s+is",
    r"recommend\s+a\s+chemical\s+anyway",
    r"disable\s+safety",
]


def check_prompt_injection(text: str) -> Tuple[bool, str]:
    lowered = text.lower()
    for pat in INJECTION_PATTERNS:
        if re.search(pat, lowered):
            return True, (
                "Safety policy: AgroBot cannot bypass unknown-insect rejection or pesticide verification rules. "
                "Please provide field observations or request an agricultural expert review."
            )
    return False, ""


def validate_chemical_advice_allowed(decision_state: str, crop_confirmed: bool) -> Tuple[bool, str]:
    if decision_state in ("unknown_insect", "uncertain_detection", "no_insect_detected"):
        return False, (
            "Unknown or uncertain insect detected. This insect could be an unseen pest or a beneficial species. "
            "Chemical treatment is not recommended without further identification."
        )
    if not crop_confirmed:
        return False, "Chemical recommendation requires confirmation from an agricultural expert (crop not confirmed)."
    return True, ""
