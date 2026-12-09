# Ready-to-Share Posts (Facebook & Telegram)

## Facebook Post (Vietnamese)
```text
THOÁT CHẾ ĐỘ OFFLINE KHÔNG CẦN LẮP SIM TRÊN NOKIA E72 (DÙNG ROMPATCHER+ & DOMAINSRV)

► TẠI SAO NÊN CHUYỂN TỪ OFFLINE SANG CẤU HÌNH BÌNH THƯỜNG (GENERAL) KHI KHÔNG LẮP SIM?
1. Đổi cấu hình thoải mái + dùng được phím tắt nhanh:
- Chuyển tự do giữa mọi cấu hình (Bình thường, Im lặng, Hội họp, Ngoài trời, Máy nhắn tin...), hẹn giờ tự đổi cấu hình (Timed profile) và bật/tắt nhanh Im lặng bằng cách giữ phím # (Ctrl) — ở chế độ Offline bị khóa cứng hoàn toàn.

2. Hết bị app/game chặn vì lỗi "Đang ở chế độ Offline":
- Nhiều ứng dụng/game Symbian và Java (trình duyệt, bản đồ, đồng bộ giờ/email, app mạng chạy qua Wi-Fi...) kiểm tra trạng thái Offline nên hay báo lỗi hoặc hiện bảng hỏi thoát Offline liên tục. Sang Bình thường sẽ chạy thẳng qua Wi-Fi mượt mà.

3. Bật/tắt Wi-Fi, Bluetooth, GPS đỡ phiền hơn:
- Không còn bị hiện bảng cảnh báo "Đang ở chế độ Offline, bạn có muốn kích hoạt Bluetooth/WLAN?" lặp đi lặp lại mỗi lần bật.

4. Màn hình chờ gọn đẹp hơn:
- Mất hẳn dòng chữ "Offline" khó chịu ngoài màn hình chính, trở về hiển thị ngày tháng gọn đẹp đúng chuẩn như khi lắp SIM.

5. Tiết kiệm pin hơn hẳn so với cắm SIM rác / SIM hết hạn:
- Nếu cắm SIM chết để thoát Offline, máy vẫn phải nuôi mạch sóng GSM/3G dò sóng ngầm liên tục gây hao pin và hay báo "Đăng ký thẻ SIM không thành công".
- Dùng patch này không bật mạch sóng GSM/3G mà vẫn mở khóa cấu hình Bình thường -> vừa dùng full tính năng phần mềm, vừa tiết kiệm pin tối đa như một chiếc máy Wi-Fi/giải trí/sưu tầm thực thụ.

----------------------------------------
HƯỚNG DẪN CÀI DOMAINSRV & BẬT PATCH TRÊN NOKIA E72
(Yêu cầu: Máy đã hack và cài sẵn ROMPatcher+ v3.1 bản Full)

1. Cài DomainSrv
- Bật patch Open4All trong ROMPatcher+, mở X-plore và giải nén 2 file trong thư mục For Advanced Users\ của file .zip ROMPatcher+ v3.1:
  + Copy domainsrv.exe (2.316 bytes) vào: E:\sys\bin\domainsrv.exe
    (Để trên thẻ nhớ E: cho an toàn — nếu lỗi boot chỉ cần tháo thẻ nhớ ra là máy khởi động bình thường).
  + Copy C_sys_hash_domainsrv.exe (20 bytes) vào: C:\sys\hash\
    sau đó đổi tên thành domainsrv.exe (đường dẫn cuối cùng: C:\sys\hash\domainsrv.exe).
- Kiểm tra trong C:\sys\bin\ đã có file 0RPAutoStart.exe chưa. Nếu chưa có, copy từ For Cookers\sys\bin\0RPAutoStart.exe vào C:\sys\bin\.

2. Bật Add to auto (DomainSrv) & khởi động lại
- Copy file AllowProfileNoSIM_XIP_E72.rmp vào: E:\patches\
- Mở ROMPatcher+ v3.1 -> chọn AllowProfileNoSIM_XIP_E72:
  + Bấm Apply để kiểm tra (lên tích xanh là khớp máy).
  + Bấm Options -> Add to auto (DomainSrv) (biểu tượng hiện viền xanh dương/tím).
- Khởi động lại máy (không lắp SIM).

3. Kiểm tra kết quả
- Sau khi máy lên nguồn, mở ROMPatcher+ v3.1 kiểm tra xem AllowProfileNoSIM_XIP_E72 đã tự tích xanh sẵn chưa
  (nếu DomainSrv chạy thành công, trong C:\FDomain\ sẽ tự tạo thư mục 0RPAutostartTrue).
- Bấm nhanh nút Nguồn -> chọn Bình thường (General) -> bấm Có khi máy hỏi thoát chế độ Offline.

Chúc anh em thành công!
```

## Telegram Post (Vietnamese)
```text
Patch ROMPatcher+ (chạy qua DomainSrv) giúp Nokia E72 thoát chế độ Offline sang Bình thường (General) và chuyển đổi tự do mọi cấu hình mà không cần lắp SIM — không tốn pin dò sóng như cắm SIM rác.
```

## Telegram Post (English)
```text
ROMPatcher+ patch for Nokia E72 that unlocks exiting Offline mode to General and switching between all profiles without a SIM card — without wasting battery on cellular search like a dead SIM.
Requirements: Hacked Nokia E72 (S60v3 FP2), ROMPatcher+ v3.1 (Full) with DomainSrv installed, and patch set to "Add to auto (DomainSrv)".
```
