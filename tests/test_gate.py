import unittest
from uncertainty_gate import DynamicsEstimate, authorize

class GateTests(unittest.TestCase):
    def test_allow(self): self.assertEqual(authorize(DynamicsEstimate(.5,.1),.9),"ALLOW")
    def test_verify(self): self.assertEqual(authorize(DynamicsEstimate(.8,.2),.9),"VERIFY")
    def test_block(self): self.assertEqual(authorize(DynamicsEstimate(1.2,.1),.9),"BLOCK")
    def test_invalid_numeric_inputs_are_rejected(self):
        for estimate in ((True, 0.1), (0.1, float("nan")), ("0.1", 0.1)):
            with self.subTest(estimate=estimate), self.assertRaises(ValueError):
                DynamicsEstimate(*estimate)
        for limit in (True, float("inf"), "0.9"):
            with self.subTest(limit=limit), self.assertRaises(ValueError):
                authorize(DynamicsEstimate(0.5, 0.1), limit)


if __name__=="__main__": unittest.main()
