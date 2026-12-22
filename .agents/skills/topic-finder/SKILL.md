---
name: topic-finder
description: Tìm chủ đề YouTube tiếng Việt, đối chiếu kho dự án và gợi ý góc thử nghiệm cho Vắt Chanh V4.
version: 4.0.0
---

# Tìm đề tài V4

1. Đọc `WORKFLOW.md` và `references/topic-formula.md`. Chạy `python .agents/skills/youtube-strategist/scripts/audit_channel.py --json`, bỏ dự án mẫu. Tìm cả kịch bản cũ có cùng luận điểm dù slug khác nhau.
2. Dùng số liệu Studio người dùng cung cấp, phân biệt với lịch sản xuất. Mặc định đề nghị năm chủ đề ở vài nhóm xe điện, pin, sạc và Wi-Fi. Nếu đã nêu nhóm, bám sát nhóm đó. Không ước lượng độ phủ hoặc hứa hẹn lượt xem khi thiếu dữ liệu.
3. Tra tài liệu gốc cho mỗi thông số. Nêu điều có thể quay, đo hoặc chứng minh. Câu hỏi đánh vào trải nghiệm, không bắt buộc con số, tranh cãi hay cảnh báo.
4. Nêu tiêu đề, slug, cấu trúc, cảnh đầu, nguồn, điều người xem học được và hướng mở rộng. Đợi chọn đề tài rồi chuyển sang `/shorts-maker` trừ khi người dùng đã chốt.
