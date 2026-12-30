"""Documentation pattern flags only. Never produces replacement clinical content."""
from __future__ import annotations

import re
import unicodedata

CRITERIA = {
    "S": "Reason for visit recorded in the subjective",
    "O": "Physical exam beyond vital signs / general appearance",
    "A": "Primary ICD-10 consistent with the written assessment",
    "P": "Plan text consistent with prescriptions and orders",
    "R": "Follow-up or outcome recorded",
    "L": "Procedure linked to the encounter's primary ICD-10",
}

# Codes that usually describe a routine/administrative encounter, not a disease visit.
ROUTINE_CODES = {"Z00.0", "Z00.1", "Z01.7", "Z76.0"}
UNLINKED_CODES = {"", "R69"}
VITALS_OR_GENERAL = re.compile(
    r"^(pa|fc|fr|tax|t|sat|spo2|peso|altura|imc|hgt|glicemia)\b|\b(beg|lote|aaa|corad[oa]|hidratad[oa]|acianotic[oa]|anicteric[oa]|afebril)\b"
)
GENERIC_ORDER_WORDS = {"exames", "exame", "rotina"}
DOSE = re.compile(r"(\d+(?:[.,]\d+)?)\s*(mg|mcg|g|ui|ml)\b")


def norm(text: str) -> str:
    text = unicodedata.normalize("NFKD", text or "")
    return "".join(c for c in text if not unicodedata.combining(c)).lower().strip()


def is_routine(code: str) -> bool:
    return (code or "").upper() in ROUTINE_CODES


def finding(enc: dict, crit: str, detail: str, field: str | None = None) -> dict:
    return {
        "encounter_id": enc["encounter_id"],
        "criterion": crit,
        "field": field,
        "detail": detail,
        "action": "manual_review_only",
    }


def check_encounter(enc: dict) -> list[dict]:
    out: list[dict] = []
    subj = norm(enc.get("subjective", ""))
    assess = norm(enc.get("assessment", ""))
    plan = norm(enc.get("plan", ""))
    primary = (enc.get("primary_icd") or "").upper()

    # S
    if not subj:
        out.append(finding(enc, "S", "Subjective is empty: reason for visit not recorded.", "subjective"))

    # O (not applicable when the patient was not present)
    if enc.get("patient_present", True):
        lines = [norm(x) for x in enc.get("objective", []) if norm(x)]
        focused = [x for x in lines if not VITALS_OR_GENERAL.search(x)]
        if not focused:
            out.append(finding(enc, "O", "Physical exam has only vital signs or general appearance.", "objective"))

    # A
    if not primary:
        out.append(finding(enc, "A", "No primary ICD-10 recorded.", "primary_icd"))
    elif is_routine(primary) and not any(w in assess for w in ("rotina", "rastreamento", "checkup", "puericultura", "pre-natal")):
        out.append(finding(enc, "A", f"Primary ICD-10 {primary} is a routine/administrative code, but the assessment describes a clinical problem.", "primary_icd"))
    elif primary.lower() not in assess:
        out.append(finding(enc, "A", f"Primary ICD-10 {primary} does not appear in the written assessment.", "primary_icd"))

    # P
    for rx in enc.get("prescriptions", []):
        drug = norm(rx.get("drug", ""))
        if drug and drug not in plan:
            out.append(finding(enc, "P", f"Prescribed drug '{rx.get('drug')}' is not mentioned in the plan text.", None))
            continue
        dose = norm(rx.get("dose", ""))
        if drug and dose:
            m = DOSE.search(dose)
            window = plan[plan.find(drug): plan.find(drug) + 60] if drug in plan else ""
            if m and m.group(0).replace(" ", "") not in window.replace(" ", ""):
                out.append(finding(enc, "P", f"Dose of '{rx.get('drug')}' in the plan text differs from the prescription ({rx.get('dose')}).", None))
    orders = [norm(o) for o in enc.get("orders", [])]
    for m in re.finditer(r"solicito ([a-z0-9]+)", plan):
        if m.group(1) in GENERIC_ORDER_WORDS:
            continue
        if m.group(1) not in orders:
            out.append(finding(enc, "P", f"Plan mentions a requested test '{m.group(1)}' that is not in the orders.", None))

    # R
    if not norm(enc.get("follow_up", "")):
        out.append(finding(enc, "R", "No follow-up or outcome recorded.", "follow_up"))

    # L
    linked = (enc.get("procedure_icd") or "").upper()
    if primary and linked != primary:
        why = "is unlinked or generic" if linked in UNLINKED_CODES else f"({linked}) differs from"
        if linked in UNLINKED_CODES:
            out.append(finding(enc, "L", f"Procedure ICD-10 {linked or '(empty)'} {why}; encounter primary is {primary}.", "procedure_icd"))
        else:
            out.append(finding(enc, "L", f"Procedure ICD-10 {linked} differs from the encounter primary {primary}.", "procedure_icd"))
    return out


