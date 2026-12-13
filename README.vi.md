# Thoát Chế Độ Offline Không Cần SIM Cho Symbian S60v3 (Nokia E72, E5-00, E63, E71)

Bộ patch **pure-XIP ROMPatcher+**, công cụ dịch ngược (disassembler) và tool tự động port sang các máy Nokia Symbian khác — giúp thoát chế độ **Offline** sang **Bình thường (General)** và chuyển đổi tự do mọi cấu hình **không cần lắp SIM**, đồng thời giữ tắt hoàn toàn mạch sóng di động RF để tiết kiệm pin hơn hẳn so với cắm SIM rác/SIM hết hạn.

> English version: [README.md](README.md).

Tác giả: **thuvipne (zunzu)** (Việt Nam).

---

## Các dòng máy đã kiểm chứng thực tế

| Dòng máy | Hệ điều hành | File Patch | Cơ chế | Cần DomainSrv? | Trạng thái |
|---|---|---|---|---|---|
| **Nokia E72** (RM-530, đa ver FW) & **Nokia E5-00** (RM-632) | S60v3 FP2 (9.3) | [**AllowProfileNoSIM_XIP_E72_E5_AutoOnline.rmp**](patches/AllowProfileNoSIM_XIP_E72_E5_AutoOnline.rmp) *(Khuyên dùng — tự giữ General sau reboot!)*<br>[AllowProfileNoSIM_XIP_E72_Universal.rmp](patches/AllowProfileNoSIM_XIP_E72_Universal.rmp) / [AllowProfileNoSIM_XIP_E5.rmp](patches/AllowProfileNoSIM_XIP_E5.rmp) *(bản cơ bản)* | Pure-XIP `sysstart.exe` + `starterclient.dll` | **Có** (`Add to auto (DomainSrv)`) | **Đã test chạy ngon** |
| **Nokia E63** (RM-437) & **Nokia E71** (RM-346) | S60v3 FP1 (9.2) | [**AllowProfileNoSIM_XIP_E63_E71_AutoOnline.rmp**](patches/AllowProfileNoSIM_XIP_E63_E71_AutoOnline.rmp) *(AutoOnline — tự giữ General sau reboot với DomainSrv)*<br>[AllowProfileNoSIM_XIP_E63.rmp](patches/AllowProfileNoSIM_XIP_E63.rmp) *(bản 3 dòng — bấm Apply ăn ngay, không cần DomainSrv)* | Pure-XIP `SysAp.exe` (`CSysApOfflineModeController` + boot handler) | **Tùy chọn** (chỉ cần DomainSrv cho bản AutoOnline) | **Đã test chạy ngon** |

---

## Lợi ích khi thoát Offline sang Cấu hình Bình thường (General)
1. **Đổi cấu hình tự do + dùng phím tắt nhanh:** Chuyển mượt giữa Bình thường, Im lặng, Hội họp, Ngoài trời, hẹn giờ cấu hình (Timed profile) và giữ phím `#` để bật/tắt nhanh Im lặng.
2. **Hết bị app/game chặn vì lỗi *"Đang ở chế độ Offline"*:** Các app Symbian/Java (trình duyệt, bản đồ, đồng bộ giờ/email, app mạng qua Wi-Fi...) chạy thẳng mượt mà.
3. **Dùng Wi-Fi, Bluetooth, GPS đỡ phiền hơn:** Không còn bảng hỏi lặp đi lặp lại mỗi lần bật kết nối trong chế độ Ngoại tuyến.
4. **Màn hình chờ gọn đẹp hơn:** Hết dòng chữ *"Offline"* ngoài màn hình chính, hiển thị ngày tháng gọn đẹp chuẩn như khi lắp SIM.
5. **Tiết kiệm pin hơn hẳn cắm SIM chết / SIM hết hạn:** Không nuôi mạch sóng GSM/3G dò sóng ngầm và không bị thông báo *"Đăng ký thẻ SIM không thành công"*.

> **Lưu ý:** Khi nào lắp SIM thật để nghe gọi/SMS/3G, nhớ tắt patch trong ROMPatcher+ (và khởi động lại máy với E72/E5-00).

---

## Hướng dẫn cài đặt

### 1. Nokia E63 & Nokia E71 (S60v3 FP1)
Vì `SysAp.exe` trên E63/E71 nằm thẳng trong XIP CORE ROM, ROMPatcher+ vá trực tiếp vào RAM ngay khi bấm Apply:
- **Bản cơ bản (KHÔNG cần DomainSrv):**
  1. Chép `patches/AllowProfileNoSIM_XIP_E63.rmp` vào `E:\patches\`.
  2. Mở **ROMPatcher+** → chọn `AllowProfileNoSIM_XIP_E63` → bấm **Apply** (lên tích xanh) *(tùy chọn: **Add to auto** thường)*.
  3. Không cần khởi động lại máy — bấm nhanh **nút Nguồn → Bình thường (General) → Có**!
- **Bản AutoOnline (tự giữ cấu hình General sau khi tắt/bật nguồn):**
  1. Cài DomainSrv (như mục 2 bên dưới) và chép `patches/AllowProfileNoSIM_XIP_E63_E71_AutoOnline.rmp` vào `E:\patches\`.
  2. Mở **ROMPatcher+ v3.1 (Full)** → **Apply** → **Options → Add to auto (DomainSrv)** → khởi động lại máy.
  3. Chuyển sang **Bình thường (General)** 1 lần — các lần khởi động sau máy tự giữ nguyên cấu hình đã chọn!

### 2. Nokia E72 & Nokia E5-00 (S60v3 FP2) — Cần ROMPatcher+ v3.1 (Full) + DomainSrv
Vì `SysAp.exe` trên E72/E5-00 nằm ở ROFS2, patch cần chạy sớm ngay lúc khởi động qua `DomainSrv` trước khi `sysstart.exe` kịp kiểm tra khe SIM:
1. **Cài DomainSrv** (bật `Open4All`, mở **X-plore**, dùng file sẵn trong `release/domainsrv/`):
   - Copy `domainsrv.exe` (2.316 bytes) vào **`E:\sys\bin\domainsrv.exe`** *(để trên thẻ nhớ `E:` cho an toàn — nếu có lỗi boot chỉ cần tháo thẻ nhớ ra là máy lên lại bình thường)*.
   - Copy `C_sys_hash_domainsrv.exe` (20 bytes) vào **`C:\sys\hash\`** rồi đổi tên thành **`domainsrv.exe`** (`C:\sys\hash\domainsrv.exe`).
   - Kiểm tra `C:\sys\bin\0RPAutoStart.exe` đã có chưa; nếu thiếu thì copy từ `release/domainsrv/0RPAutoStart.exe` vào `C:\sys\bin\`.
2. **Bật Add to auto (DomainSrv):**
   - Copy `patches/AllowProfileNoSIM_XIP_E72_E5_AutoOnline.rmp` *(khuyên dùng — tự giữ cấu hình General/cấu hình vừa chọn sau khi khởi động lại!)* vào **`E:\patches\`**.
   - Mở **ROMPatcher+ v3.1 (Full)** → bấm **Apply** (kiểm tra lên tích xanh) → **Options → Add to auto (DomainSrv)** (hiện viền xanh dương/tím).
3. **Khởi động lại máy** (không lắp SIM).
4. Mở ROMPatcher+ v3.1 kiểm tra patch đã tự tích xanh sẵn chưa (khi DomainSrv chạy thành công, trong `C:\FDomain\` sẽ tự tạo thư mục `0RPAutostartTrue`) → bấm nhanh **nút Nguồn → Bình thường (General) → Có**. Từ lần khởi động sau máy sẽ tự giữ nguyên cấu hình đã chọn!

---

## Tài liệu kỹ thuật & mở rộng sang máy khác
- 🔬 [docs/TECHNICAL.md](docs/TECHNICAL.md) — Giải thích chi tiết boot sequence, P&S keys, mã máy Thumb-1 cho cả FP1 & FP2.
- 📱 [docs/PORTING_GUIDE.md](docs/PORTING_GUIDE.md) — Hướng dẫn dùng `tools/generate_nosim_patch.py` để port sang các máy Nokia khác (E52, E71, N86, N96, 5800...).
- 🔥 [docs/CFW_COOKING.md](docs/CFW_COOKING.md) — Hướng dẫn tích hợp vào CFW (ROFS2/UDA).
- 🔁 [PROJECT_HANDOFF.md](PROJECT_HANDOFF.md) — Tài liệu bàn giao đầy đủ để tiếp tục phát triển trên máy khác.

---

## Ủng hộ / Donate
Nếu dự án giúp ích cho bạn, mời ủng hộ mình một cốc cà phê nhé ☕:

- **PayPal:** https://paypal.me/thuvipne

