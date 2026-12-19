import unittest
from fastapi.testclient import TestClient
from src.app import app
class ApiTests(unittest.TestCase):
    def setUp(self): self.client=TestClient(app)
    def test_health(self):
        res=self.client.get("/api/health")
        self.assertEqual(res.status_code,200);self.assertTrue(res.json()["synthetic"])
    def test_dashboard(self):
        res=self.client.get("/")
        self.assertEqual(res.status_code,200);self.assertIn("Real Estate Analytics",res.text)
    def test_valid_question(self):
        res=self.client.post("/api/ask",json={"question":"River Mosaic có tiện ích gì?"})
        self.assertEqual(res.status_code,200);self.assertEqual(res.json()["citations"][0]["source_id"],"P04:amenities")
    def test_invalid_question(self): self.assertEqual(self.client.post("/api/ask",json={"question":"a"}).status_code,422)
    def test_no_external_provider_needed(self):
        res=self.client.post("/api/ask",json={"question":"Có bao nhiêu căn hộ?"})
        self.assertEqual(res.json()["value"],1194)
if __name__=="__main__": unittest.main()
