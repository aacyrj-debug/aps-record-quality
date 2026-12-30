import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import rules as cc  # noqa: E402


def base(**kw):
    enc = {
        "encounter_id": "SYN-T001", "patient_present": True,
        "subjective": "Paciente refere dor de garganta ha 2 dias.",
        "objective": ["BEG, LOTE, AAA.", "Oroscopia: hiperemia de orofaringe."],
        "assessment": "Faringite aguda (J02.9).", "primary_icd": "J02.9", "procedure_icd": "J02.9",
        "plan": "Sintomaticos.", "follow_up": "Retorno se piora.", "prescriptions": [], "orders": [],
    }
    enc.update(kw)
    return enc


def crits(enc):
    return sorted(f["criterion"] for f in cc.check_encounter(enc))


class Rules(unittest.TestCase):
    def test_clean_record_has_no_flags(self):
        self.assertEqual(crits(base()), [])

    def test_empty_subjective(self):
        self.assertEqual(crits(base(subjective="")), ["S"])

    def test_exam_only_vitals(self):
        self.assertEqual(crits(base(objective=["PA 120x80 mmHg.", "BEG, LOTE, AAA, corado."])), ["O"])

    def test_absent_patient_skips_exam(self):
        self.assertEqual(crits(base(patient_present=False, objective=[])), [])

    def test_routine_code_as_primary(self):
        self.assertEqual(crits(base(primary_icd="Z76.0", procedure_icd="Z76.0")), ["A"])

    def test_routine_code_ok_for_routine_visit(self):
        enc = base(subjective="Puericultura.", assessment="Exame de rotina de saude da crianca (Z00.1).",
                   primary_icd="Z00.1", procedure_icd="Z00.1")
        self.assertEqual(crits(enc), [])

    def test_dose_mismatch(self):
        enc = base(plan="Omeprazol 20 mg 1x/dia.", prescriptions=[{"drug": "omeprazol", "dose": "40 mg"}])
        self.assertEqual(crits(enc), ["P"])

    def test_prescribed_drug_missing_from_plan(self):
        enc = base(prescriptions=[{"drug": "amoxicilina", "dose": "500 mg"}])
        self.assertEqual(crits(enc), ["P"])

    def test_generic_exam_request_not_flagged(self):
        self.assertEqual(crits(base(plan="Solicito exames de rotina.")), [])

    def test_named_test_missing_from_orders(self):
        self.assertEqual(crits(base(plan="Solicito hba1c.")), ["P"])

    def test_missing_follow_up(self):
        self.assertEqual(crits(base(follow_up="")), ["R"])

    def test_unlinked_procedure(self):
        self.assertEqual(crits(base(procedure_icd="R69")), ["L"])
        self.assertEqual(crits(base(procedure_icd="")), ["L"])


