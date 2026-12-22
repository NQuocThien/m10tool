---
name: video-maker
description: Làm video tiếng Việt 16:9 theo quy trình V4 từ chủ đề đã kiểm chứng hoặc theo yêu cầu trực tiếp.
version: 4.0.0
---

# Video dài V4

1. Đọc `WORKFLOW.md`, `references/script-writing-guide.md` và `references/channel-vi.md`. Nếu người dùng chọn làm video ngang, thực hiện theo yêu cầu. Khi tư vấn mở rộng từ Short, dùng tiêu chí trong `youtube-strategist`, chỉ ra dữ liệu thiếu và đề xuất giá trị bổ sung.
2. Viết kịch bản chuyên sâu, ba tiêu đề và hai dòng bìa ngắn. Duyệt trước khi tạo prompt. Dùng 24–28 cảnh làm gợi ý. Độ dài theo câu chuyện và phép đo, không ép số phút.
3. Dùng `python make_video.py --new <slug>` cho dự án mới. Dự án Short có sẵn dùng cùng thư mục, không ghi đè tệp Short. Thêm `script_vi.txt` và các dòng `long:01`… trong `sources.md`. Chạy `python make_video.py <slug> --check-script long`.
4. Chuẩn bị `video_vi/`, `prompts_vi_video.txt`, `prompts_vi_img.txt` và các cảnh thật hoặc biểu đồ trong `studio_v4.json`. Dùng `python make_video.py <slug> --review`, xem toàn bộ báo cáo.
5. Sau khi xử lý lỗi, chạy `python make_video.py <slug> --thumb-top "DÒNG ĐẦU" --thumb-bottom "DÒNG NHẤN"`. Tạo `youtube_vi.md` với tiêu đề, mô tả, nguồn, mốc chương đối chiếu SRT và câu hỏi cho người xem. Rà quyền và khai báo AI. Gắn Video liên quan từ Short phù hợp sau khi xuất bản.
