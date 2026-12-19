# Chuẩn bị phỏng vấn (REVER – AI & Data Engineer Intern)

## Demo trong 3–5 phút

1. Chạy `python run.py` và mở `data/processed/quality_summary.json`. Giải thích 1.248 đầu vào = 1.194 hợp lệ + 54 bị loại. Vì sao bản ghi trùng chuẩn hóa khác với bản ghi xung đột?
2. Chạy `python -m src.app`, mở localhost:8000. Lọc Thủ Đức, giá tối đa 3 tỷ: dashboard dùng <=, có 140 tin; hỏi "dưới 3 tỷ" trả 138 (dấu <). Không được gọi đó là chênh lệch giá thị trường thật.
3. Hỏi "Atlas Garden có tiện ích gì?" và chỉ vào nguồn P01:amenities. Hỏi thông tin số điện thoại để chứng minh từ chối ngoài phạm vi.
4. Mở evaluation/results.csv: 24 fact, 10 analytics, 12 abstention. Chạy 40 bài kiểm thử. Nói rõ benchmark nhỏ, tự soạn, đã dùng trong phát triển; chưa phải đo LLM thật.

## 10 câu cần tự trả lời được

- Dữ liệu từ đâu? Hai CSV do generator tạo, không crawl bất kỳ trang bất động sản nào. Seed cố định giúp tái lập.
- Vì sao dùng median thay vì mean? Median ít nhạy với giá ngoại lệ; phải tính median trên từng tin, không lấy trung bình các median khu vực.
- Giá/m² tính thế nào? price_vnd / area_m2, rồi median theo district. Giá chào không đồng nghĩa giao dịch.
- Vì sao cần normalize trước dedup? Hai cách viết giá/diện tích khác nhau có thể là cùng giá trị.
- Xử lý conflict? Cùng ID nhưng tuple chuẩn hóa khác => quarantine toàn bộ. Không tự chọn dữ liệu mới nhất khi không có quy tắc nghiệp vụ.
- SQL injection phòng thế nào? WHERE chuẩn bị sẵn và truyền tham số; truy vấn DB read-only.
- TF-IDF là gì? Trọng số từ/ngữ tự giúp xếp hạng văn bản. Dùng char n-gram, cosine; lọc dự án và chủ đề để tránh sai nguồn.
- Khác RAG và truy xuất local? RAG có retrieval + generation; baseline này chỉ trích xuất, LLM adapter tùy chọn đã có code nhưng chưa chạy provider thật.
- Vì sao không dùng LLM tính giá? Phép tính nên lấy kết quả xác định từ DB/dữ liệu cấu trúc; LLM chỉ chọn/trích nguồn.
- Đánh giá chất lượng AI? Match source ID, expected fact, metric exact/rounded, abstention. 46 ca cố định không chứng minh hệ thống đúng 100% trong thực tế; cần bộ test độc lập, câu hỏi thực tế đã ẩn danh và human review.

## Giải thích bug đã sửa trong quá trình làm

Lần đầu đánh giá 44/46. Câu "Maple Square bãi xe ở đâu?" bị nhận 2 chủ đề (parking và district). Quy tắc mới ưu tiên chủ đề cụ thể hơn khi "ở đâu" chỉ là cách hỏi. Câu "giá trung vị trên toàn bộ dữ liệu" bị hiểu "trên" là so sánh ngưỡng; sửa regex chỉ kiểm tra "trên" theo sau bởi số. Rerun 46/46. Không tuyên bố cải thiện Recall@3 bởi cả hai variant đều đạt 24/24 trên bộ nhỏ.

## Việc bạn cần tự thực hành trước khi nộp/đi phỏng vấn

- Chạy lại lệnh trên Windows, mở dashboard, kiểm tra UI.
- Đọc src/pipeline.py và tự thêm rule từ chối giá bằng 0 hoặc thay ngưỡng diện tích; chạy test lại.
- Thêm một câu hỏi mới không có trong cases.json, quan sát kết quả, giải thích cách sửa nếu sai.
- Tập viết một SQL group by district; tính median giá/m² bằng pandas, kiểm tra với dashboard.
- Tự trình bày contribution: AI hỗ trợ tạo code; bạn phải hiểu, chạy lại, kiểm tra và sửa từng phần trước khi ghi kỹ năng vào CV.
- Không nói đã tích hợp hệ thống REVER, đã triển khai quyền truy cập theo vai trò, đã có dữ liệu thật hoặc đã đo hiệu quả LLM ngoài nếu chưa thực hiện.
