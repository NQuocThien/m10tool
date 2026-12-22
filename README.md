# Vắt Chanh Công Nghệ · Studio V4

**[Đăng YouTube và theo dõi bình luận](docs/youtube-publisher.md)** · Mở từ Biên tập V4 hoặc chạy `run_publisher.bat`.

*Vắt sạch thông số, giữ lại cách dùng.*

Giọng chuẩn cho Short và video ngang là **Tech Baritone V3**. Xem [quy trình sản xuất V4](WORKFLOW.md) để giữ đúng giọng, mẫu Chanh và cách kiểm tra bản xuất.

Ứng dụng Windows tạo video giải thích công nghệ tiếng Việt. Có thể thử chủ đề bằng Short 9:16, sau đó mở rộng thành video 16:9 nếu có thêm bằng chứng và người xem muốn tìm hiểu sâu.

## Bắt đầu

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\run_studio.bat
```

Dùng Python 3.12 x64. Studio ưu tiên `.venv`. Cần Chrome nếu dùng Bot Google Flow. Đặt biến môi trường `GEMINI_API_KEY` cho giọng Gemini, hoặc chọn Edge TTS. Tạo giọng mới cần mạng. Kiểm tra nguồn, rà hình và phân tích CSV chạy cục bộ.

- [Hướng dẫn nhanh](HUONG_DAN_SU_DUNG.md) cho giao diện Studio.
- [Quy trình V4](WORKFLOW.md) gồm mẫu cấu hình, lệnh CLI, các mốc thời gian và cách mở lại dự án cũ.
- [Tham chiếu](docs/configuration-reference.md) và [xử lý sự cố](docs/troubleshooting.md).
- [Hồ sơ tài nguyên](resources/CREDITS.md) để đối chiếu giấy phép âm thanh và hình ảnh.

## Điểm mới

1. Năm mẫu viết lời, sổ nguồn theo cảnh và kiểm tra các con số, phát biểu tuyệt đối, kết bài lặp.
2. Xem trước từng cảnh với vùng phụ đề, OCR Windows phát hiện chữ thừa và mã màu. Có cảnh báo khi OCR không khả dụng.
3. Chèn tư liệu tự quay, ảnh thật hoặc biểu đồ từ số liệu của người làm video. Giữ nguyên các tệp gốc.
4. Canh chữ theo mốc từ Edge hoặc tín hiệu giọng nói. Xuất SRT cho cả hai định dạng.
5. Đọc MP4 thực tế, phân tích nhiều lần xuất CSV YouTube Studio theo ID, phân biệt lượt xem và lượt xem có chủ đích.

## Kiểm thử

```powershell
.\.venv\Scripts\python.exe run_tests.py
```

Bộ kiểm thử dùng tệp tạm và âm thanh mẫu, có dựng và giải mã MP4 ở cả hai tỷ lệ. Không gửi prompt, tạo giọng trực tuyến hoặc đăng video.

## Tệp chính

- `app.py` và `core/studio_v4.py` quản lý giao diện, `auto_flow.py` gửi prompt.
- `make_video.py` khởi tạo và dựng ngang. `.agents/skills/shorts-maker/scripts/build_shorts.py` cùng `make_shorts.py` dựng dọc.
- `core/editorial.py`, `media_plan.py`, `review.py` phụ trách nguồn, cảnh, kiểm tra hình. `core/standards.py` là nơi thay đổi chuẩn Short.
- `core/speech_timing.py`, `subtitles.py`, `tts.py`, `tts_cache.py` và `renderer.py` xử lý thoại, chữ và kết xuất.
- `core/analytics.py` và `.agents/skills/youtube-strategist/scripts/audit_channel.py` xử lý báo cáo.
- `projects/` chứa dữ liệu riêng, video và lịch sử cục bộ. Thư mục này không đưa vào Git. Hãy sao lưu riêng.
