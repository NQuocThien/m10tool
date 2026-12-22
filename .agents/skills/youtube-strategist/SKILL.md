---
name: youtube-strategist
description: Phân tích kho sản xuất, CSV Studio hoặc ảnh chỉ số và đề xuất thử nghiệm kênh Vắt Chanh V4.
version: 4.0.0
---

# Chiến lược V4

Chạy `python .agents/skills/youtube-strategist/scripts/audit_channel.py` trước khi tư vấn. Lệnh không có CSV chỉ kiểm kê kho sản xuất. Dùng `--check-topic "<ý tưởng>"` để so chủ đề và đọc lời gốc khi có dấu hiệu trùng. Nhãn nhóm chủ đề là gợi ý dựa trên từ khóa.

Với CSV dùng `--csv "Table data.csv" --as-of "<mốc chốt thực>" --history projects/analytics_v4.sqlite`. Nếu chưa biết thời điểm, bỏ `--as-of` và nêu giới hạn. Không suy diễn ngày đăng từ tập tin. Đọc `references/diagnostic-matrix.md` và `references/growth-playbook.md` trước khi đưa kết luận. Khi có ảnh, trích đúng số và kỳ báo cáo nhìn thấy.

Ghi rõ số liệu quan sát, giả thuyết và phép thử đề xuất. Nêu lượt xem có chủ đích riêng. Dùng `assets/channel_profile.json` cho ngưỡng nội bộ và `core/standards.py` cho thời lượng. Không nói kênh đã bị phạt, cần đặt lại thuật toán hoặc chủ đề có độ phủ cố định nếu thiếu bằng chứng. Chuyển sang `/video-maker` khi có đủ dữ liệu và hướng mở rộng, hoặc người dùng yêu cầu video ngang.
