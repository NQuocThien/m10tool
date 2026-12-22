---
name: shorts-maker
description: Tạo và rà soát video 9:16 độc lập hoặc cắt từ video ngang bằng Studio V4, kèm nguồn, cảnh thật và biểu đồ.
version: 4.0.0
---

# Shorts V4

1. Đọc `WORKFLOW.md` và `references/short-config-schema.md`. Viết 6–7 câu dễ nghe, khoảng 24–34 giây, 3 tiêu đề ngắn. Chọn một trong năm cấu trúc và kết bằng một giá trị cụ thể. Không bắt buộc câu bỏ lửng, số gây sốc, lời đăng ký hay nhãn tập. Duyệt nội dung trước prompt.
2. Dùng `python make_video.py --new-short <slug> --template test` hoặc mẫu phù hợp. Dùng `--init-v4` nếu dự án cũ cần tệp V4. Thay dàn ý và nội dung mẫu. Lưu `script_short_vi.txt`, `shorts_config_vi.json` và `sources.md`. Chạy `python make_video.py <slug> --check-script short`.
3. Gắn cảnh tự quay và biểu đồ theo `studio_v4.json`. Dùng `.agents/rules/prompt_rules.md` cho cảnh còn lại. Tải vào `video_short_vi/`. Nếu tái sử dụng video ngang, chọn 1–2 câu chuyện độc lập theo số cảnh gốc, dùng nguồn `long`.
4. Chạy `python .agents/skills/shorts-maker/scripts/build_shorts.py <slug> --review`. Đọc hình, chữ và cảnh báo. Sửa lỗi đáng kể trước khi bỏ `--review` để dựng. Chỉ dùng `--strict` khi muốn mọi cảnh báo chặn dựng.
5. Kiểm tra MP4, SRT và bộ đăng trong `shorts_vi/`. Báo thời lượng đo từ MP4. Mốc 38 giây là cảnh báo biên tập. Kiểm tra quyền, khai báo AI theo trường hợp, hỏi người xem về trải nghiệm thật.
