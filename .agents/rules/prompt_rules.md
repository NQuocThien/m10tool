# Quy tắc biên tập V4

Đọc [quy trình chung](../../WORKFLOW.md). Ưu tiên yêu cầu cụ thể của người dùng.

1. Viết lời tiếng Việt, đề xuất tiêu đề, chỉ rõ các số liệu cần kiểm tra. Khi làm video mới, xin duyệt lời trước khi sinh prompt nếu người dùng chưa duyệt hay ủy quyền.
2. Lưu nguồn trong `sources.md` cho từng cảnh ngắn hoặc dài. Đối chiếu thiết bị, điều kiện, đơn vị, ngày và ngoại lệ. Bỏ con số thiếu căn cứ. Phân biệt ảnh minh họa, ảnh tự quay, kết quả đo và thông số do hãng công bố.
3. Mỗi câu một dòng. Mỗi cảnh lấy đúng một nguồn từ media đánh số, ảnh/video thật hoặc biểu đồ trong `studio_v4.json`. Dùng `short` và `long` riêng. Chỉ gửi Flow những cảnh cần minh họa.
4. Tách tệp `prompts_short_vi_video.txt` và `prompts_short_vi_img.txt` cho 9:16, bỏ `short_` với 16:9. Dòng chú thích `# Cảnh 03 [VIDEO]` hoặc `# Cảnh 02 [IMG]` đứng ngay trước từng prompt tiếng Anh một dòng. Giữ số gốc dù cảnh khác được tự quay.
5. Dùng nền kem ấm, Chanh màu vàng có lá xanh và kính tròn đen, nét vector đồng nhất. Giữ gương mặt và chi tiết chính ngoài vùng phụ đề. Dùng tên màu, không đưa mã hex, chữ hoặc số vào tranh. Không mô phỏng phép đo bằng AI. Không xóa dấu nhận diện.
6. Kiểm nguồn, xem trước bằng `--review`, rà thang đo và hình dạng Chanh, đọc lại các cảnh báo. Không dùng ngày chỉnh sửa hoặc độ dài file để suy ra phản ứng của người xem.
