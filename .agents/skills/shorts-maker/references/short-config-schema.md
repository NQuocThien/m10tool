# Shorts Config Schema V4 (`shorts_config_vi.json`)

Array of **1 standalone Short object** (Shorts-First Mode 1) or **1–2 standalone Short objects** (Repurpose Mode 2).

## Fields
- `id`: Filename slug (e.g. `short_01_gan_charger_trap`)
- `main_topic`: Concise topic tag (`14–28 chars`). **NO `TẬP 1/4`!**
- `badge`: Sub-angle tag (`12–24 chars`, e.g. `BÓC MẼ PHẦN CỨNG`). **NO `TẬP 1/4`!**
- `title_line1`: 3.2s Hook Banner Line 1 (`16–26 chars`)
- `title_line2`: 3.2s Hook Banner Line 2 (`20–38 chars`)
- `accent_color`: `#D35400`, `#F4C430`, or `#7CB342` (VI)
- `scenes` nên gồm 6–7 số cảnh bắt đầu từ 1, hướng đến 24–34 giây. Ưu tiên video mở đầu. Ảnh tĩnh ở đầu và thời lượng từ 38 giây đều có cảnh báo.
- `thumb_scene`: 1-based hero scene int
- `thumb_big_text`: 2-line `\n`-separated uppercase hook (`2–4 words/line`)
- `thumb_sub_badge`: Top thumbnail badge (`VẮT CHANH CÔNG NGHỆ`) — **NO `TẬP 1/4`!**
- `skip_outro` mặc định là `true`. Dùng `--with-outro` khi muốn ghép thẻ kết.
- `has_related_video`: `false` in Stage-1 Probe; set `true` once `16:9` Long-form video is published
- `yt_titles`: 3 Curiosity-Gap titles (`<65 chars` + `#shorts`), never spoiling verdict upfront
- `yt_description`, `yt_pinned_comment`, `thumb_desc`, `thumb_prompt` (`--ar 9:16` + mandatory `Negative:` block)

## Tệp cảnh V4

`voice_speed` tùy chọn cho mỗi Short, mặc định 1.04, chấp nhận từ 0.85 đến 1.25. Giảm nhẹ khi đọc nhiều đơn vị. Kiểm tra lại MP4 và SRT.

Dữ liệu dựng nằm trong `studio_v4.json` cạnh tệp cấu hình Short, xem ví dụ ở `WORKFLOW.md`. `scenes` và `thumb_scene` luôn trỏ về số trong kịch bản. ID phải duy nhất, chỉ dùng chữ, số, gạch dưới, gạch nối và dấu chấm ở giữa. `caption_y` điều chỉnh vị trí cho từng cảnh. `--meta-only` chỉ xuất lại bìa và tài liệu đăng.
