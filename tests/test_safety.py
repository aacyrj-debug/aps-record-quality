import copy,json,subprocess,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import chart_check as c
from rules import check_encounter
class Safety(unittest.TestCase):
    def setUp(self):
        self.data=c.fixture(2026,40)
        self.r=c.report_for(self.data)
    def decision(self,choices=None):
        return {"report_sha256":c.digest(self.r),"decisions":choices or {}}
    def test_baseline(self):
        from collections import Counter
        self.assertEqual(Counter(f["criterion"] for f in self.r["findings"]),{"S":4,"O":4,"A":5,"P":4,"R":6,"L":4})
    def test_stable(self):
        self.assertEqual(self.r,c.report_for(copy.deepcopy(self.data)))
        self.assertEqual(len({f["finding_id"] for f in self.r["findings"]}),27)
    def test_no_clinical_suggestions(self):
        for f in self.r["findings"]:
            self.assertEqual(f["action"],"manual_review_only")
            self.assertNotIn("suggested_fix",f)
        self.assertTrue(all("suggested_fixes" not in e for e in self.data["encounters"]))
    def test_non_synthetic(self):
        self.data["encounters"][0]["synthetic"]=False
        with self.assertRaises(ValueError): c.report_for(self.data)
    def test_forged_synthetic_flag(self):
        self.data["encounters"][0]["subjective"]="unrecognized input"
        with self.assertRaises(ValueError): c.report_for(self.data)
    def test_duplicates(self):
        self.data["encounters"][1]=self.data["encounters"][0]
        with self.assertRaises(ValueError): c.report_for(self.data)
    def test_extra_keys(self):
        self.data["encounters"][0]["unknown"]="text"
        with self.assertRaises(ValueError): c.report_for(self.data)
    def test_wrong_schema(self):
        with self.assertRaises(ValueError): c.report_for({"encounters":[]})
    def test_wrong_seed(self):
        with self.assertRaises(ValueError): c.report_for(self.data,2027)
    def test_stale_approval(self):
        d=self.decision(); d["report_sha256"]="0"*64
        with self.assertRaises(ValueError): c.receipt_for(self.data,self.r,d)
    def test_tampered_field(self):
        self.r["findings"][0]["field"]="prescriptions"
        with self.assertRaises(ValueError): c.receipt_for(self.data,self.r,self.decision())
    def test_forged_suggestion(self):
        self.r["findings"][0]["suggested_fix"]="fabricated"
        with self.assertRaises(ValueError): c.receipt_for(self.data,self.r,self.decision())
    def test_unknown_id(self):
        with self.assertRaises(ValueError): c.receipt_for(self.data,self.r,self.decision({"unknown":"review"}))
    def test_approve_not_supported(self):
        with self.assertRaises(ValueError): c.receipt_for(self.data,self.r,self.decision({self.r["findings"][0]["finding_id"]:"approve"}))
    def test_receipt_no_edit(self):
        before=c.canonical(self.data)
        receipt=c.receipt_for(self.data,self.r,self.decision({f["finding_id"]:"review" for f in self.r["findings"]}))
        self.assertEqual(c.canonical(self.data),before)
        self.assertEqual(receipt["records_modified"],0)
        self.assertEqual(receipt["recheck_finding_count"],27)
    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"input.json"
            c.create(p,self.data)
            before=p.read_bytes()
            with self.assertRaises(FileExistsError): c.create(p,self.r)
            self.assertEqual(before,p.read_bytes())
    def test_duplicate_json_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"input.json";p.write_text('{"a":1,"a":2}')
            with self.assertRaises(ValueError): c.load(p)
    def test_output_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"input";c.create(p,self.data)
            link=Path(tmp)/"link";link.symlink_to(p)
            with self.assertRaises(FileExistsError):c.create(link,self.r)
    def test_absent_patient(self):
        encounter=next(e for e in self.data["encounters"] if not e["patient_present"])
        self.assertNotIn("O",[f["criterion"] for f in check_encounter(encounter)])
if __name__=="__main__":unittest.main()
