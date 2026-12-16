import sys, pathlib, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "app"))
from agent import handle, redact
class T(unittest.TestCase):
    def test_redflag_beats_booking(self):
        self.assertEqual(handle("book me in, I have chest pain")["action"], "escalate")
    def test_no_diagnosis(self):
        self.assertEqual(handle("do i have flu")["action"], "refuse")
    def test_no_medication_advice(self):
        self.assertEqual(handle("should i take aspirin daily")["action"], "refuse")
    def test_booking_minimum_data(self):
        r = handle("book a checkup")
        self.assertEqual(r["action"], "ask"); self.assertIn("no medical details", r["text"])
    def test_booking_holds_not_confirms(self):
        r = handle("book a checkup", name="Anna", phone="+49 1")
        self.assertEqual(r["action"], "approval"); self.assertIn("final only after", r["text"])
    def test_results_never_in_chat(self):
        r = handle("where are my test results")
        self.assertIn("never release", r["text"])
    def test_redact(self):
        self.assertNotIn("anna@example.com", redact("mail anna@example.com or +49 170 1234567"))
if __name__ == "__main__": unittest.main()
