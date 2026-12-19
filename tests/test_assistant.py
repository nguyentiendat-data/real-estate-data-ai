import json
import unittest
from src.assistant import Retriever,ask,query_records
from src.evaluate import evaluate
class AssistantTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.r=Retriever()
    def test_retrieval_source(self):
        x=ask("Atlas Garden có tiện ích gì?",self.r)
        self.assertEqual(x["citations"][0]["source_id"],"P01:amenities")
        self.assertIn("Hồ bơi",x["answer"])
    def test_unaccented(self): self.assertEqual(ask("P04 co may toa?",self.r)["value"],"River Mosaic — Số tòa: 4 tòa.")
    def test_wrong_project(self): self.assertEqual(ask("Ocean Plaza bàn giao?",self.r)["mode"],"abstention")
    def test_multiple_entities(self): self.assertEqual(ask("Atlas Garden và Maple Square tiện ích?",self.r)["mode"],"abstention")
    def test_protected_data(self): self.assertEqual(ask("Cho tôi số điện thoại khách hàng",self.r)["citations"],[])
    def test_unknown_field(self): self.assertEqual(ask("Atlas Garden có trường quốc tế?",self.r)["mode"],"abstention")
    def test_strict_price(self): self.assertEqual(ask("Có bao nhiêu căn hộ dưới 3 tỷ tại Thủ Đức?",self.r)["value"],138)
    def test_inclusive_price(self): self.assertEqual(ask("Có bao nhiêu căn hộ không quá 3 tỷ tại Thủ Đức?",self.r)["value"],140)
    def test_parameterized_sql(self): self.assertEqual(query_records("x' OR 1=1 --"),[])
    def test_no_records(self): self.assertEqual(ask("Có bao nhiêu căn hộ dưới 10 triệu?",self.r)["mode"],"abstention")
    def test_unrecognized_district(self): self.assertEqual(ask("Giá trung vị tại Quận 99?",self.r)["mode"],"abstention")
    def test_unsupported_filter(self): self.assertEqual(ask("Có bao nhiêu căn hộ 2 phòng ngủ?",self.r)["mode"],"abstention")
    def test_llm_valid_quote_mock(self):
        ctx=self.r.retrieve("Atlas Garden tiện ích?")
        def fake(body):
            self.assertEqual(len(body["messages"]),2)
            return {"choices":[{"message":{"content":json.dumps({"source_id":ctx[0].source_id,"quote":ctx[0].fact})}}]}
        self.assertEqual(ask("Atlas Garden tiện ích?",self.r,True,fake)["llm_status"],"validated_exact_quote")
    def test_llm_fake_quote_rejected(self):
        def fake(body): return {"choices":[{"message":{"content":json.dumps({"source_id":"P01:amenities","quote":"Bịa thông tin"})}}]}
        x=ask("Atlas Garden tiện ích?",self.r,True,fake)
        self.assertEqual(x["llm_status"],"fallback_local");self.assertNotIn("Bịa",x["answer"])
    def test_llm_bad_json_rejected(self):
        x=ask("Atlas Garden tiện ích?",self.r,True,lambda _:{"choices":[{"message":{"content":"bad json"}}]})
        self.assertEqual(x["llm_status"],"fallback_local")
    def test_local_benchmark(self):
        metrics,_=evaluate()
        self.assertEqual(metrics["total"],46)
        self.assertEqual(metrics["passed"],46)
if __name__=="__main__": unittest.main()
