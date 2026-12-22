# Hướng dẫn nhanh · Vắt Chanh V4

Sau bước 6, mở **Biên tập V4 → Đăng YouTube** để [tải video, hẹn giờ và theo dõi bình luận](docs/youtube-publisher.md).

1. Chạy `run_studio.bat`. Trong **Dựng Video**, tạo dự án, chọn một trong năm cấu trúc rồi thay toàn bộ câu gợi ý, tiêu đề và mô tả mẫu. Nếu đã có dự án cũ, chọn nó và vào **Biên tập V4 → Thêm tệp V4**. Không bắt buộc chuyển đổi để dựng lại.
2. Trong **Biên tập V4**, chọn đúng khổ hình. Mở **Nguồn**, cập nhật từng câu có số liệu bằng lời nguyên văn và tài liệu kèm điều kiện áp dụng. Bấm **Kiểm nguồn** trước khi tạo hình.
3. Nếu có cả hai kịch bản, chọn khổ cần biên tập. Hai thẻ dùng chung lựa chọn này khi mở lời, thư mục và sắp xếp tư liệu. Dùng **Gắn cảnh quay** để nhập video hoặc ảnh thật. **Tạo biểu đồ** nhận 2–4 giá trị chung đơn vị. Ghi nguồn và lưu phép đo. **Dùng lại cảnh gốc** chỉ gỡ lựa chọn thay thế. Mở **Cấu hình** để đặt giây bắt đầu và vị trí phụ đề cho từng cảnh.
4. Với cảnh minh họa, gửi prompt qua **Bot Google Flow**, chọn thủ công định dạng trên Flow, tải media về đúng thư mục. Dùng **Sort Resource** khi tải theo thứ tự prompt. Đánh số theo cảnh gốc, kể cả khi có cảnh được thay thế.
5. Bấm **Rà hình và lời** để mở báo cáo. Xem kỹ nhãn, thang đo, gương mặt Chanh, vùng phụ đề và danh sách tài nguyên thiếu giấy phép. Tạo lại cảnh lỗi. Có thể chọn dừng trước khi dựng nếu còn cảnh báo.
6. Quay lại **Dựng Video**, kiểm tra **Tech Baritone · V3 (Mặc định)**, bấm **Nghe thử** rồi dựng. Studio nhớ giọng bạn chọn khi đóng ứng dụng. Nghe kỹ tên thiết bị, số liệu và câu chuyển cảnh. Xem lại ngày đăng, khai báo AI theo nội dung và quyền sử dụng trước khi xuất bản.
7. Vào **Biên tập V4 → Nhập CSV Studio**, nhập mốc chốt số liệu thực. Lịch sử nằm ở `projects/analytics_v4.sqlite`. Nếu báo thiếu mốc hoặc thiếu APV, bổ sung vào CSV trước khi cân nhắc mở rộng.

[Xem các ví dụ và quy trình CLI](WORKFLOW.md).
