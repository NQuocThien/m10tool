# Quy trình sản xuất video V4 · Vắt Chanh Công Nghệ

**Vắt sạch thông số, giữ lại cách dùng.** Mỗi tập giải quyết một câu hỏi. Người xem cần thấy được hiện tượng, hiểu lý do và biết cách tự kiểm tra.

| Hạng mục | Chuẩn của kênh |
|---|---|
| Giọng | **Tech Baritone V3** · `gemini:voice_5mxlq1k9luls` · nam miền Bắc, trầm, rõ, nhấn từ khóa |
| Nhân vật | Chanh vàng, một lá xanh, kính tròn đen, nét viền xanh đậm, nền kem. Dùng cùng một mẫu trong mọi cảnh và trên bìa. |
| Short | 1080 × 1920, 6–7 cảnh, mục tiêu 24–34 giây. Rà lại khi dài từ 38 giây. |
| Video ngang | 1920 × 1080 cho dự án V4. Mở thẳng vào nội dung. Có thể bắt đầu với 24–28 cảnh rồi điều chỉnh theo bằng chứng. |
| Bản tham chiếu | [Video USB-C đã chốt](projects/usb_c_sac_duoc_khong_chep_anh/chanh_v2/shorts_vi/usb_c_giong_V3.mp4) · [Các khung hình](projects/usb_c_sac_duoc_khong_chep_anh/evidence/chanh_v2.jpg) |

Bản tham chiếu nằm trong kho sản xuất cục bộ. Khi dùng máy khác, cần mang theo thư mục dự án nếu muốn mở các tệp này.

## 1. Chọn câu hỏi trước khi tạo dự án

1. Dùng `/youtube-strategist` để xem dữ liệu Studio nếu có. Kho dự án chỉ cho biết đã sản xuất gì. Ngày sửa tệp không cho biết ngày đăng.
2. Dùng `/topic-finder` tìm tình huống quen thuộc về xe điện, pin, sạc, cáp hoặc Wi-Fi. So cả tên và lời thoại cũ. Với đề tài đã làm, nêu rõ phép thử hoặc góc nhìn mới.
3. Chốt một câu hỏi, một cách chứng minh và một hành động người xem có thể làm. Chọn mẫu phù hợp.

| Mẫu | Dùng khi |
|---|---|
| `guide` | Hướng dẫn thao tác và cách nhận biết thành công |
| `test` | Giữ ổn định điều kiện, thay một yếu tố và đo lại |
| `compare` | So sánh cùng tiêu chí và nêu đánh đổi |
| `explain` | Giải thích hiện tượng và ngoại lệ |
| `warning` | Có dấu hiệu rủi ro và hướng dẫn xử lý có căn cứ |

Mở [Studio](run_studio.bat) → **Dựng Video → Tạo Dự Án Mới**. Chọn Short hoặc video ngang, rồi chọn mẫu. Với dự án cũ, chọn **Biên tập V4 → Thêm tệp V4** để bổ sung phần còn thiếu.

Các lệnh PowerShell bên dưới chạy theo từng bước từ thư mục gốc. Đổi `$slug` và câu hỏi cho tập thực tế. Chỉ chạy lệnh tạo mới một lần.

```powershell
$py = ".\.venv\Scripts\python.exe"
$shorts = ".agents/skills/shorts-maker/scripts/build_shorts.py"
$audit = ".agents/skills/youtube-strategist/scripts/audit_channel.py"
$voice = "gemini:voice_5mxlq1k9luls"
$slug = "wifi_vi_tri"
& $py $audit
& $py $audit --check-topic "Đặt bộ kích sóng ở đâu trong nhà ống?"
& $py make_video.py --list
& $py make_video.py --new-short $slug --template test
```

Với dự án ngang mới dùng `--new` thay cho `--new-short`. Với dự án cũ dùng `& $py make_video.py --init-v4 $slug`.

## 2. Chốt lời và nguồn

Dùng `/shorts-maker` cho Short hoặc `/video-maker` cho video ngang. Thay toàn bộ dàn ý mẫu. Mỗi dòng là một cảnh. Viết lời như đang chỉ cho một người cách tự làm. Chốt lời và tiêu đề trước khi tạo hình, trừ khi đã được giao tự quyết.

| Nhịp của Short | Ví dụ từ tập USB-C |
|---|---|
| Cảnh 1 | Điện thoại báo sạc nhưng laptop không hiện ảnh. Đưa cả hai thiết bị vào khung đầu. |
| Cảnh 2 | Khoan mua dây mới. Kiểm tra điện thoại trước. |
| Cảnh 3–4 | Mở khóa, kéo thông báo, chọn Truyền tệp. Mỗi thao tác khớp lời đọc. |
| Cảnh 5 | Cho thấy ảnh được kéo sang máy tính. |
| Cảnh 6–7 | Thử dây đã từng chép ảnh. Giải thích vì sao sạc được vẫn có thể thiếu đường dữ liệu. |

Lưu `script_short_vi.txt` và `shorts_config_vi.json`. Đặt ID riêng, danh sách `scenes`, `thumb_scene`, hai dòng mở đầu, chữ bìa, ba tiêu đề, mô tả và bình luận ghim. Số cảnh bắt đầu từ 1. Đối chiếu [cấu trúc cấu hình](.agents/skills/shorts-maker/references/short-config-schema.md).

Mở **Biên tập V4 → Nguồn**. Trong `sources.md`, chép nguyên văn câu đã duyệt, nguồn gốc, phạm vi và ngày đối chiếu. Mỗi nguồn một dòng. Dùng `long:03` cho cảnh 3 bản ngang. Thay dấu gạch đứng trong lời bằng `/` khi điền bảng.

| Cảnh | Lời thoại | URL hoặc tệp | Điều kiện và giới hạn | Ngày đối chiếu |
|---|---|---|---|---|
| short:04 | Chạm vào thông báo sạc qua USB, rồi chọn Truyền tệp. | https://support.google.com/android/answer/9064445?hl=vi | Android kết nối máy Windows tin cậy. Tên tùy chọn có thể khác. | 2026-12-22 |

Bấm **Kiểm nguồn** hoặc chạy `& $py make_video.py $slug --check-script short`. Mở tài liệu để kiểm tra từng số liệu, đơn vị, điều kiện và ngoại lệ. Bộ kiểm tra chỉ rà hồ sơ và một số mẫu câu. Nếu dùng số đo riêng, lưu bản ghi trong `evidence/` và dẫn đúng tệp. Khi sửa lời, cập nhật nguồn và chạy lại.

## 3. Chọn hình cho từng cảnh

| Nội dung | Cách làm |
|---|---|
| Chanh xuất hiện | Ưu tiên dùng lại cùng hàm vẽ hoặc tài sản nhân vật. Chỉ thay nét mặt, tư thế, vị trí và đạo cụ. So khung đầu, giữa và cuối của các cảnh cạnh nhau. |
| Thao tác thiết bị | Ưu tiên quay thật, ẩn dữ liệu riêng tư. Nếu phải mô phỏng, ghi rõ **Minh họa Android** hoặc nhãn tương ứng trong suốt cảnh. |
| Số đo, biểu đồ, nhãn, thông số | Dựng bằng code hoặc công cụ biểu đồ của V4. Đặt tên trục, đơn vị, nguồn và cùng thang so sánh. Phân biệt ví dụ tính toán với kết quả đo. |
| Bối cảnh hoặc chuyển động phức tạp | Có thể dùng Google Flow. Nếu Chanh đổi dáng, kính, lá hoặc trang phục, thay cảnh bằng đồ họa dùng mẫu chung. |

Tham khảo [hàm vẽ Chanh và giao diện Android](projects/usb_c_sac_duoc_khong_chep_anh/motion.py) và [các cảnh dựng lại](projects/usb_c_sac_duoc_khong_chep_anh/chanh_v2/scenes.py). Hai tệp chứa đường dẫn và thời lượng riêng của tập USB-C. Sao chép phần cần dùng sang dự án mới trước khi sửa. Hộp cáp ở cảnh 2 dùng hình cuộn dây trên bao bì trơn để tránh chữ giả.

**Khi dùng Flow**, chỉ viết prompt cho cảnh cần tạo. Mỗi prompt tiếng Anh một dòng sau chú thích `# Cảnh 02 [VIDEO]` hoặc `# Cảnh 03 [IMG]`. Giữ số gốc trong `prompts_short_vi_video.txt` và `prompts_short_vi_img.txt`. Dùng tên màu, yêu cầu bề mặt trống và thêm chữ bằng code. Kiểm tra khổ, chế độ, số bản và chi phí trước khi gửi. Giữ dấu nhận diện công cụ.

Đưa tệp vào `video_short_vi/`. Tải video trước, ảnh sau theo thứ tự prompt nếu dùng **Sort Resource**. Bỏ qua sắp xếp khi đã đánh số `01_`, `02_`… Kiểm tra đúng một nguồn cho mỗi câu, kể cả khi xen cảnh tự quay hoặc biểu đồ.

### Cấu hình thay thế theo cảnh

Trong **Biên tập V4**, chọn đúng khổ rồi dùng **Gắn cảnh quay**, **Tạo biểu đồ** hoặc **Dùng lại cảnh gốc**. Ví dụ `studio_v4.json` dưới đây dùng số liệu giả lập, cần thay trước khi xuất bản.

```json
{
  "version": 4,
  "template": "test",
  "short": {
    "1": {"type": "real", "file": "footage/router.mp4", "start": 0.5},
    "3": {"caption_y": 1020},
    "4": {
      "type": "chart",
      "title": "Tốc độ tại phòng ngủ",
      "values": {"Cạnh cửa": 32, "Hành lang": 48},
      "unit": "Mbps",
      "source": "Minh họa, chưa đo"
    }
  },
  "long": {}
}
```

- `real` trỏ đến ảnh hoặc phim trong dự án. `start` tính bằng giây, chỉ dùng với phim. Âm thanh gốc không được trộn vào giọng đọc. Nếu clip thật ngắn hơn lời, V4 giữ khung cuối. Video ngang có cấu hình V4 luôn xuất 1920×1080 và giữ trọn khung của tư liệu thật. Dùng ảnh hoặc video cùng khổ đầu ra để hạn chế cắt khung.
- `chart` vẽ biểu đồ 2–4 cột ngang cùng đơn vị, gốc 0. Điền nguồn ngắn trên hình và ghi chi tiết trong `sources.md`. Không để AI vẽ chữ hay thang đo.
- `caption_y` là tọa độ trên của lớp phụ đề cao 270 px, từ 450 đến 1500 trong khung dọc 1080×1920, mặc định 1205. Chọn vị trí tránh mắt và chi tiết quan trọng. Khi cắt từ kịch bản ngang, cấu hình theo số cảnh gốc trong `long`.
- `media` là mặc định, lấy tệp đã đánh số. Mỗi dòng thoại ứng với một cảnh. Ví dụ trên chỉ cần đặt các tệp `02_`, `03_`, `05_`, `06_` trong `video_short_vi/` nếu có sáu câu. Tệp thay thế ưu tiên hơn tệp gốc. Cảnh bị thiếu, trùng số hoặc tham chiếu ngoài dự án sẽ báo lỗi.

## 4. Duyệt hình trước khi tạo giọng

```powershell
& $py $shorts $slug --dry-run
& $py $shorts $slug --review
```

Mở `review_short.html` hoặc bấm **Rà hình và lời**. Hai lệnh trên không gọi TTS. V4 lấy mẫu đầu, 45% và 80% phần clip còn lại, đánh dấu vùng phụ đề dọc và dùng OCR Windows trên hình minh họa nếu có thể.

- Xem kỹ logo lạ, chữ trên hộp, mã màu, ký tự sai, số và hình dạng thiết bị. Giữ nhãn kỹ thuật đã đối chiếu. Sửa hoặc thay cảnh có chữ lỗi.
- So các lần Chanh xuất hiện. Kiểm tra banner đầu không che lá, kính hoặc mắt. Đặt phụ đề tránh nút bấm và số liệu. Báo cáo là khung mẫu, cần xem cả bản xuất.
- Mở [hồ sơ quyền sử dụng](resources/CREDITS.md). Xác minh nhạc, hiệu ứng, logo và tư liệu ngoài. `assets.sha256` chỉ phát hiện tệp thay đổi.
- Dùng `--strict` khi muốn dừng trước TTS nếu còn cảnh báo. Với chế độ thường, xem từng cảnh báo trước khi quyết định dựng.

## 5. Thu giọng Tech Baritone V3 và dựng

**Trong Studio**, chọn **Dựng Video → Tech Baritone · V3 (Mặc định)** rồi **Nghe thử** và **Giọng + Nhạc**. Studio nhớ lựa chọn thủ công theo mã giọng khi đóng. Giọng chuẩn dùng phong cách thuyết minh nam miền Bắc, âm trung trầm, phát âm rõ và nhấn từ khóa. Thiết lập nằm ở `core/config.py`.

**Trong PowerShell**, dùng lệnh có `--voice` dưới đây để chỉ định đúng giọng ngay cả khi dự án đã ghi nhớ giọng khác. Khi bỏ cờ, CLI ưu tiên giọng trong `tts_manifest.json` rồi đến mặc định của kênh.

```powershell
& $py $shorts $slug --voice $voice
```

- Giữ nhịp đọc tự nhiên. Short mặc định 1,04×, đệm 0,35 giây, banner tối đa 3,2 giây. Có thể đặt `voice_speed` từ 0,85 đến 1,25 trong từng mục của `shorts_config_vi.json`. Bản USB-C đã chốt căn riêng từng câu theo hình.
- Nghe lại toàn bộ `audio_short_vi/full_voiceover.mp3`. Rà phát âm tên riêng, đơn vị, tiếng thở, câu lặp, thiếu âm đầu và cuối. Kiểm tra tên giọng thực tế trong nhật ký khi dịch vụ chuyển model dự phòng. Nếu thấy Charon, nghe lại và tạo lại đúng Baritone khi khả dụng.
- Khi đổi cách đọc, chỉnh `resources/pronunciation_vi.json`. Khi phụ đề tách sai cụm, kiểm tra `resources/vi_compound_words.txt`. Phụ đề Gemini được căn theo tín hiệu âm thanh và khoảng nghỉ. Edge ưu tiên mốc từ nếu khớp.
- Sao lưu bản đã duyệt trước khi đổi giọng hoặc dựng lại cùng ID. Cache có hồ sơ sẽ tạo lại các câu thay đổi. Thư mục MP3 cũ thiếu hồ sơ có thể dùng lại âm thanh sẵn có. Khi cần tạo lại toàn bộ, chọn **Ép tạo lại Audio**, hoặc dùng `--force-tts` cho Short và `--force` cho bản ngang. Việc này tiêu tốn hạn mức TTS.

**Khi chỉ đổi giọng trên phim đã chốt**, lưu giọng mới riêng, căn từng câu theo mốc cảnh và SRT, phối lại với nhạc và hiệu ứng, rồi ghép bằng `-c:v copy` sang MP4 mới. So thời lượng và luồng hình với bản đã duyệt. [Ví dụ phối giọng USB-C](projects/usb_c_sac_duoc_khong_chep_anh/chanh_v2/mix_v3.py) có mốc cắt riêng, không chạy nguyên tệp cho tập khác.

## 6. Kiểm tra và bàn giao

- [ ] Xem MP4 từ đầu đến cuối trên màn hình dọc, một lần tắt tiếng để đọc chữ và một lần bật tiếng để so lời với hình.
- [ ] Kiểm tra thời lượng MP4 thực, chuyển cảnh, phụ đề, âm đầu và cuối từng câu, độ rõ của giọng trên nhạc. Rút câu thừa trước khi tăng tốc.
- [ ] Bìa đọc được ở kích thước nhỏ. Tiêu đề và bìa không lặp nguyên câu. Mô tả nêu nguồn và giới hạn của ví dụ. Bình luận ghim hỏi về trải nghiệm cụ thể.
- [ ] Trong `shorts_vi/`, kiểm tra MP4, SRT, `*_thumb.jpg` và `*_dang_bai.txt` cùng ID. Dùng `--meta-only` để làm lại bìa và bộ đăng. Ghi rõ tệp được chọn nếu có nhiều phiên bản.
- [ ] Đối chiếu quyền sử dụng và [hướng dẫn công bố AI của YouTube](https://support.google.com/youtube/answer/14328491?hl=vi). Ghi lại thời điểm công khai thực tế.
- [ ] Để xuất bản, mở **Biên tập V4 → Đăng YouTube**. [Kiểm tra kênh và duyệt tác vụ](docs/youtube-publisher.md). Giữ cửa sổ kết nối đến khi bình luận xuất hiện, sau đó tự ghim trên YouTube.

## 7. Đo lường và chọn chủ đề mở rộng

Có thể thử 11h45 hoặc 19h30 theo giờ Việt Nam. Dùng **Biên tập V4 → Nhập CSV Studio** hoặc các lệnh sau.

```powershell
& $py $audit --csv "Table data.csv" --as-of "2026-12-10T19:30:00+07:00" --history projects/analytics_v4.sqlite
& $py $audit --csv "Table data.csv" --json
```

Thay mốc ví dụ bằng **thời điểm chốt dữ liệu thực**. Có thể cung cấp cột `As of` thay cho `--as-of`. Mốc không có múi giờ dùng UTC+7. Nếu chỉ có ngày đăng, công cụ dùng cuối ngày để tránh duyệt sớm. CSV UTF-8 hỗ trợ dấu phẩy, chấm phẩy hoặc tab. Tệp cần tiêu đề hoặc ID. Chọn đúng loại nội dung trong Studio rồi thêm cột `Content type` nếu thiếu. Ghi `Shorts` hoặc `Video`. Nếu không có loại, công cụ chỉ tự nhận diện Short qua `#shorts` và video dài qua thời lượng trên 180 giây.

```csv
Video ID,Video title,Content type,Video publish time,Duration,Views,Engaged views,Average percentage viewed (%),Stayed to watch (%),Subscribers,As of
demo_01,Du lieu gia lap,Shorts,2026-12-08T19:30+07:00,30,2300,1700,78,71,6,2026-12-10T19:30+07:00
```

Mặc định chỉ gợi ý mở rộng khi đủ 48 giờ, từ 2.000 lượt xem và APV từ 75%. Nếu có tỷ lệ ở lại dưới 65%, ưu tiên thử lại mở đầu. Thiếu APV hoặc ngày thì chưa duyệt. Đây là tiêu chí nội bộ trong `.agents/skills/youtube-strategist/assets/channel_profile.json`.

So sánh lượt xem có chủ đích, tỷ lệ ở lại, APV, số đăng ký và bình luận. Lịch sử SQLite lưu từng ID và mốc chốt. Chỉ so các lần xuất cùng cách lọc và khoảng thời gian tương thích. CSV tích lũy ở ngày thứ bảy không cho biết riêng 48 giờ đầu. Ngày sửa tệp chỉ mô tả việc sản xuất.

## 8. Dựng video ngang

Dùng `/video-maker` khi có nhu cầu hoặc góc mở rộng rõ ràng. Đưa vào phép đo mới, trường hợp ngoại lệ hoặc bảng so sánh. Lấy 24–28 cảnh làm gợi ý, không kéo dài để đạt số phút. Tạo `script_vi.txt`, `prompts_vi_video.txt`, `prompts_vi_img.txt`, `video_vi/` và `youtube_vi.md` trong cùng dự án. Điền nguồn cho các cảnh `long`.

```powershell
& $py make_video.py $slug --check-script long
& $py make_video.py $slug --review
& $py make_video.py $slug --voice $voice --thumb-top "SÓNG ĐẦY VẠCH" --thumb-bottom "SAO VẪN CHẬM?"
```

Video mặc định vào thẳng nội dung. Kiểm tra MP4, `subtitles_vi.srt`, `thumbnail_vi.jpg` và mô tả. Khi bản dài đã công khai, gắn Video liên quan từ Short cùng chủ đề trong YouTube Studio. Dựng video xong không tự kích hoạt đăng.

Khi dự án có hai khổ, chọn **Video 16:9** trong Studio trước khi sửa lời, mở thư mục hoặc sắp xếp media. Duyệt `review_long.html` và lặp lại bước kiểm tra giọng, nguồn, phụ đề và quyền sử dụng.
