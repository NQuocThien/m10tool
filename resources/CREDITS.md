# Nguồn & giấy phép tài nguyên

Ghi nguồn cho từng file trong `resources/` để có bằng chứng khi YouTube báo Content ID hoặc khi cần kiểm tra lại.
Mỗi khi thêm/đổi nhạc, âm thanh, intro, logo: cập nhật bảng này.

> Các ô “Cần điền” đang chờ xác minh. Điền URL hoặc đường dẫn tới hồ sơ gốc, điều khoản và ngày theo dạng YYYY-MM-DD.

V4 lưu mã SHA-256 của 10 tệp hiện có trong [assets.sha256](assets.sha256). Mã này chỉ giúp phát hiện việc thay tệp. Hai bản `bgm.mp3` và `bgm_vi.mp3` hiện có nội dung giống nhau. Cần đối chiếu giấy phép cho đúng bản ghi.

Nếu nhận cảnh báo ASSET, mở tệp để đối chiếu và cập nhật hồ sơ sau khi xác minh. Trong PowerShell, chạy `Get-FileHash -Algorithm SHA256 .\resources\bgm_vi.mp3` với tên tệp tương ứng. Cập nhật đúng dòng trong `assets.sha256`, giữ hai dấu cách giữa mã và tên tệp.

| File | Loại | Nguồn / công cụ tạo | Điều kiện sử dụng (license) | Ngày thêm | Ghi chú |
|---|---|---|---|---|---|
| `bgm.mp3` | Nhạc nền | Cần điền (nhạc do AI tạo?) | Cần điền | Cần điền | Nhạc nền mặc định |
| `bgm_vi.mp3` | Nhạc nền video dài | Cần điền | Cần điền | Cần điền | |
| `bgm_shorts.mp3` | Nhạc nền Shorts | Cần điền | Cần điền | Cần điền | |
| `nastelbom-no-copyright-music-617067.mp3` | Nhạc nền | Cần điền (tên file gợi ý tác giả "nastelbom") | Cần điền — lưu link trang tải + điều khoản | Cần điền | |
| `sfx_pop.wav` | Hiệu ứng âm thanh | Cần điền | Cần điền | Cần điền | |
| `sfx_whoosh.wav` | Hiệu ứng âm thanh | Cần điền | Cần điền | Cần điền | |
| `shorts_cta_vi.mp3` | Giọng CTA cuối Short | TTS (giọng AI) | Theo điều khoản dịch vụ TTS đang dùng | Cần điền | |
| `intro_vi.mp4` | Intro kênh | Cần điền | Cần điền | Cần điền | Mặc định tắt |
| `logo_vi.jpg`, `banner_vi.jpg` | Nhận diện kênh | Ảnh AI theo `prompts_brand_vi.txt` | Theo điều khoản dịch vụ tạo ảnh | Cần điền | |

## Nhạc do AI tạo
Với nhạc tạo bằng AI, ghi thêm: tên công cụ, gói tài khoản lúc tạo (một số dịch vụ chỉ cho dùng thương mại với gói trả phí), ngày tạo, và lưu prompt/link bài gốc nếu có.
