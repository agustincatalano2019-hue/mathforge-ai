import unittest,tempfile,json
from pathlib import Path
from mathforge.verifier import scalar,verify
from mathforge.problems import generate
from mathforge.solver import solve
from mathforge.pipeline import run
from mathforge.audit import run as audit
class Tests(unittest.TestCase):
    def test_fraction_equivalence(self): self.assertTrue(verify("1/2","2/4","scalar").accepted)
    def test_precedence(self):self.assertEqual(scalar("2+3*4"),14)
    def test_power(self):self.assertEqual(scalar("2**-3"),scalar("1/8"))
    def test_wrong(self):self.assertFalse(verify("1","2","scalar").accepted)
    def test_zero_division(self):self.assertFalse(verify("1","1/0","scalar").accepted)
    def test_function(self):self.assertFalse(verify("1","abs(-1)","scalar").accepted)
    def test_boolean(self):self.assertFalse(verify("1","True","scalar").accepted)
    def test_exponent(self):self.assertFalse(verify("1","2**1000","scalar").accepted)
    def test_set_order(self):self.assertTrue(verify(["1","2"],["2","1"],"set").accepted)
    def test_vector_order(self):self.assertFalse(verify(["1","2"],["2","1"],"vector").accepted)
    def test_polynomial_padding(self):self.assertTrue(verify(["1","2"],["1","2","0"],"polynomial").accepted)
    def test_invalid_truth(self):
        with self.assertRaises(ValueError):verify("x","1","scalar")
    def test_unknown_policy(self):
        with self.assertRaises(ValueError):solve(next(generate(1)),"bad")
    def test_deterministic(self):self.assertEqual(list(generate(5,44)),list(generate(5,44)))
    def test_all_families(self):
        for p in generate(300,19):
            with self.subTest(case=p.id):self.assertTrue(verify(p.expected,solve(p),p.kind).accepted)
    def test_audit(self):
        r=audit(20);self.assertTrue(r["all_rejected"]);self.assertEqual(r["metamorphic_cases"],r["metamorphic_passed"])
    def test_external(self):
        from mathforge.evaluate_external import score
        p={"id":"x","split":"test","expected":"1/2","kind":"scalar","family":"rational"}
        self.assertEqual(score([p],[{"id":"x","answer":"2/4"}])["accuracy"],1)
        self.assertEqual(score([p],[])["coverage"],0)
        with self.assertRaises(ValueError): score([p],[{"id":"z","answer":"1"}])
    def test_pipeline(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d);r=run(10,42,path);self.assertEqual(r["problems"],120);self.assertEqual(r["decisions"],360)
            rows=[json.loads(x) for x in (path/"dataset.jsonl").read_text().splitlines()]
            train={x["fingerprint"] for x in rows if x["split"]=="train"};test={x["fingerprint"] for x in rows if x["split"]=="test"};self.assertFalse(train&test)
            index={x["id"]:x for x in rows}
            for pair in map(json.loads,(path/"preferences_train.jsonl").read_text().splitlines()):
                p=index[pair["problem_id"]];self.assertEqual(p["split"],"train")
                parse=lambda x: x if p["kind"]=="scalar" else json.loads(x)
                self.assertTrue(verify(p["expected"],parse(pair["chosen"]),p["kind"]).accepted)
                self.assertFalse(verify(p["expected"],parse(pair["rejected"]),p["kind"]).accepted)
if __name__=="__main__":unittest.main()
