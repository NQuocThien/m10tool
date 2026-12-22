# Đăng YouTube từ Vắt Chanh V4

Mở **Biên tập V4 → Đăng YouTube** hoặc chạy [run_publisher.bat](../run_publisher.bat). Mỗi video cần được duyệt một lần. Cửa sổ này hoạt động độc lập với cửa sổ dựng phim.

## Kết nối lần đầu

1. Nếu vừa cài dự án, cài các gói trong `requirements.txt` vào môi trường Python của Studio.
2. Trong Google Cloud, chọn dự án của kênh và bật [YouTube Data API v3](https://console.cloud.google.com/apis/library/youtube.googleapis.com). Cấu hình màn hình đồng ý OAuth. Nếu ứng dụng đang ở chế độ thử nghiệm, thêm tài khoản quản lý kênh vào danh sách người thử nghiệm.
3. Tạo [OAuth client loại Desktop app](https://console.cloud.google.com/auth/clients), tải JSON và giữ ở thư mục riêng ngoài dự án. Không gửi JSON hay mã xác thực qua chat.
4. Bấm **Kết nối Google**, chọn JSON, đăng nhập trong trình duyệt rồi kiểm tra tên và ID kênh. Ứng dụng yêu cầu quyền `youtube.force-ssl` để quản lý video và bình luận. Chỉ cấp quyền cho dự án bạn tin cậy.
5. Những lần sau chọn **Dùng phiên đã lưu**. Phiên lưu trong kho thông tin xác thực Windows. **Quên phiên** gỡ thông tin đăng nhập cục bộ. Có thể thu hồi quyền tại [tài khoản Google](https://myaccount.google.com/connections).

## Chọn một cách đăng

| Trường hợp | Thao tác |
| --- | --- |
| Có MP4 đã duyệt | **Chọn MP4**, kiểm tra tiêu đề, mô tả và lời bình. Với Short, V4 đọc `shorts_config_vi.json` theo ID hoặc dùng mục duy nhất nếu tệp đổi tên. Trường `yt_pinned_comment` là lời bình dự kiến. |
| Đã tải video lên YouTube | Dán URL hoặc ID, nhập lời bình rồi chọn **Theo dõi và bình luận khi công khai**. Cũng dùng cách này nếu đã tải lên bằng agent với ô bình luận để trống. |
| Chỉ muốn đọc | Dán URL rồi bấm **Xem bình luận gần đây**. Không cần tạo tác vụ đăng. |

Đối với MP4 mới, mặc định là **Riêng tư**. Muốn tự công khai theo lịch, chọn **Hẹn giờ** và nhập giờ Việt Nam dạng `YYYY-MM-DD HH:MM`. Chọn đúng đối tượng và khai báo nội dung tổng hợp. Bỏ trống lời bình với video dành cho trẻ em hoặc khi chỉ cần tải video. Bấm **Xem lại và tải lên**, kiểm tra kênh, tệp và lịch trước khi xác nhận. Vào YouTube Studio kiểm tra [lịch công khai](https://developers.google.com/youtube/v3/docs/videos#status.publishAt), phụ đề và ảnh thu nhỏ. Agent chỉ tải MP4 và thông tin trong biểu mẫu.

## Khi video công khai

- Giữ máy thức và cửa sổ đăng kết nối. Agent kiểm tra ngay sau khi nhận tác vụ và khoảng 90 giây một lần. Đóng cửa sổ sẽ ngừng kiểm tra. Lịch đã được YouTube chấp nhận vẫn do YouTube thực hiện. Mở lại và kết nối đúng kênh để tiếp tục các tác vụ đã duyệt.
- Khi video công khai và xử lý xong, agent tìm bình luận cấp đầu của chính kênh trùng nội dung. Nếu chưa có, agent [đăng một bình luận](https://developers.google.com/youtube/v3/docs/commentThreads/insert) rồi mở liên kết. Nếu video đã công khai khi xác nhận, bình luận có thể xuất hiện ngay.
- Kiểm tra tài khoản trên trình duyệt. Chọn **⋮ → Ghim** rồi xác nhận. Nếu trình duyệt chưa mở, chọn dòng video và **Mở để ghim**. Kênh cần bật tính năng nâng cao. Ghim mới sẽ thay bình luận đã ghim trước đó.
- Chọn dòng video rồi **Bật / tắt tìm bình luận mới**. Khi có bình luận mới, mở **Bình luận mới** và nhấp đúp vào dòng muốn thả tim. Để tìm theo tên hoặc nội dung, dùng **Xem để thả tim**. Bộ theo dõi chỉ chạy trong phiên hiện tại, xem tối đa 100 bình luận cấp đầu gần nhất mỗi lượt và giữ tối đa 200 mục trong hộp thư. Có thể bỏ sót bình luận nếu lượng tương tác vượt giới hạn này.
- [API bình luận](https://developers.google.com/youtube/v3/docs/comments) không cung cấp thao tác ghim hay thả tim của chủ kênh. Hoàn tất hai thao tác này [trên YouTube](https://support.google.com/youtube/answer/6000964?hl=vi). Trạng thái đã bình luận chỉ xác nhận lời bình đã tồn tại.

## Xử lý sự cố

- **Dừng / tiếp tục bình luận** áp dụng cho lời bình đang chờ. Muốn đổi lịch hoặc ẩn video, thao tác trong YouTube Studio.
- Nếu kết nối bị ngắt khi tải lên, kiểm tra video trong Studio trước. Nếu đã có video, dùng ID để theo dõi. Agent giữ mã băm tệp để tránh tải trùng. Nếu chắc chắn chưa có video nhưng tệp bị khóa, có thể tải qua Studio rồi dùng ID.
- Nếu bị ngắt khi gửi bình luận, chọn **Kiểm tra ngay**. Agent chỉ đối chiếu và không gửi lại khi chưa xác định được kết quả. Kiểm tra thủ công khi bình luận bị tắt, bị giữ lại hoặc đã rà 1.000 mục mà vẫn chưa xác định được.
- Dữ liệu tác vụ gồm ID kênh, ID video, lời bình, trạng thái và ID bình luận nằm tại `%LOCALAPPDATA%\VatChanhStudio\publisher.sqlite`. Giữ lại tệp này để tiếp tục công việc và tránh gửi trùng.
