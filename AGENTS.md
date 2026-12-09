# AGENTS.md – Hướng dẫn cho AI agent (Antigravity) làm tiếp dự án HistoBox

> Đọc hết file này trước khi làm bất cứ việc gì. Sau đó đọc `docs/06-quy-trinh-lam-viec.md` và chọn việc trong `docs/04-ke-hoach-backlog.md`.

## 1. Dự án là gì (30 giây)

**HistoBox** là dự án của học sinh lớp 7–9, Trường Tiểu học – THCS Pascal (phường Nghĩa Đô, Hà Nội), dự thi **"Học sinh, sinh viên với ý tưởng khởi nghiệp" lần IX (SV_STARTUP)**, khối THCS, lĩnh vực *Giáo dục, văn hóa, du lịch, tài chính và dịch vụ*. Giáo viên hướng dẫn: thầy Phạm Văn Bằng (GV Tin học) – người duyệt mọi thay đổi.

Sản phẩm: **thẻ lịch sử gắn chip NFC**. Cắm thẻ vào **Hộp HistoBox** (Raspberry Pi 4) → mô hình 3D hiện thành **hologram** trong kim tự tháp mica đặt trên màn hình nằm ngửa → loa đọc thuyết minh (giọng học sinh thu âm) kèm phụ đề → câu hỏi trắc nghiệm → tính điểm theo đội → đút đủ 3 thẻ liên quan được thưởng **"Bộ ba lịch sử"**. Người xem cũng có thể **chạm thẻ bằng điện thoại của chính mình** (NFC hoặc QR), không cài gì.

## 2. Hạn chót (không lùi được)

| Mốc | Ngày |
|---|---|
| Đăng ký tên dự án với phường | **18/12/2026** |
| **Đóng băng tính năng** (sau mốc này chỉ sửa lỗi) | **20/12/2026, tối** |
| Thử nghiệm với học sinh lớp 7 | 21–22/12/2026 |
| Nộp hồ sơ cấp phường | **16h00 thứ Sáu 25/12/2026** |

## 3. Quy tắc bắt buộc

1. **Không tự ý thêm tính năng, nội dung hay thay đổi ngoài backlog.** Muốn làm thêm: ghi đề xuất theo mẫu (thêm gì – ở đâu – nội dung – lý do) vào `HANDOFF-LOG.md` và chờ thầy Bằng duyệt.
2. **Không viết hay sửa nội dung lịch sử** (`narration`, `quiz`, `hotspots`, `sources` trong `data/*.json`). Học sinh viết, giáo viên Lịch sử duyệt. Agent chỉ được tạo khung có đánh dấu `TODO-HS`.
3. **Phải chạy được khi không có mạng** (Pi ở gian hàng, lớp học). Không thêm CDN. Thư viện mới chép vào `vendor/` kèm file giấy phép.
4. **Không thêm bước build, framework nặng hay TypeScript.** HTML + JavaScript ES modules + Python thuần, chú thích bằng **tiếng Việt**. Học sinh phải đọc hiểu được để trả lời giám khảo.
5. **Giữ nguyên giao thức WebSocket và cấu trúc gói thẻ** trong `docs/02-dac-ta-he-thong.md`. Nếu buộc phải đổi: cập nhật tài liệu trong cùng lần sửa và ghi vào `HANDOFF-LOG.md`.
6. **Bản quyền:** mô hình, ảnh, âm thanh chỉ dùng loại CC0, CC BY, phạm vi công cộng hoặc tự làm. Loại phi thương mại (NC) chỉ dùng để trình diễn, phải ghi rõ. Luôn điền `credit` khi dùng CC BY.
7. **Không thu thập dữ liệu cá nhân học sinh.** Số liệu chỉ ghi tên đội, mã thẻ, đúng/sai, thời gian.
8. **Kê khai AI:** mỗi lần làm xong một việc, ghi một dòng vào `AI-LOG.md` (thể lệ cuộc thi bắt buộc kê khai công cụ AI, mục đích, phạm vi).
9. **Trung thực về kiểm thử:** cái gì chưa chạy trên phần cứng thật (Pi, RC522, NFC điện thoại) phải ghi "chưa thử trên thiết bị thật".
10. **Raspberry Pi 4**, Raspberry Pi OS 64-bit, giao diện X11. GPIO dùng **RPi.GPIO kiểu đánh số BOARD** (thư viện `mfrc522` dùng kiểu này). Không trộn với gpiozero.
11. Làm trên nhánh git riêng cho mỗi việc. Không đẩy thẳng lên nhánh chính khi chưa được duyệt.

## 4. Bản đồ thư mục

```
/                        gốc kho = gốc Web App (GitHub Pages phục vụ từ đây)
├─ AGENTS.md             file này
├─ HANDOFF-LOG.md        nhật ký bàn giao giữa các phiên làm việc (ghi sau mỗi việc)
├─ AI-LOG.md             nhật ký dùng AI để kê khai trong hồ sơ dự thi
├─ README.md             hướng dẫn chạy và cài đặt (cho người dùng, học sinh)
├─ .agent/rules/         quy tắc cho Antigravity (tóm tắt mục 3)
├─ .agent/workflows/     quy trình lặp lại: /bat-dau-viec, /chay-thu, /them-the, /ket-thuc-viec
├─ docs/
│  ├─ 01-cuoc-thi.md            thể lệ, tiêu chí chấm, ràng buộc
│  ├─ 02-dac-ta-he-thong.md     kiến trúc, giao thức, cấu trúc dữ liệu, phần cứng, sơ đồ chân
│  ├─ 03-quyet-dinh-va-danh-gia.md  các quyết định đã chốt, câu hỏi còn mở, bảng khả thi
│  ├─ 04-ke-hoach-backlog.md    lộ trình đến 25/12 và danh sách việc có tiêu chí hoàn thành
│  ├─ 05-ho-so-thuyet-minh.md   hồ sơ dự thi, trang tóm tắt, Canvas, 7 mục nội dung
│  ├─ 06-quy-trinh-lam-viec.md  ai làm gì, vòng làm một việc, cách đề xuất, cách bàn giao
│  └─ tai-nguyen/               danh mục nguồn 3D/2D miễn phí (CSV + trang HTML)
├─ index.html, css/, js/  Web App (3 chế độ: screen, holo, phone)
├─ data/tran.json        gói thẻ "Đại Việt thời Trần" (hiện có 3 thẻ MẪU)
├─ assets/               audio/, models/, img/
├─ vendor/three/         Three.js r160 (MIT), chạy không mạng
├─ pi/                   dịch vụ đọc thẻ cho Raspberry Pi, systemd, kiosk
└─ tools/                công cụ phụ (sẽ thêm theo backlog)
```

## 5. Chạy thử nhanh

```bash
python3 -m http.server 8000
# Màn chiếu, giả lập:  http://localhost:8000/?ws=off   (bấm "Bấm để bắt đầu", rồi nút "Giả lập")
# Điện thoại:          http://localhost:8000/?id=TRAN-SK01
# Hologram:            http://localhost:8000/?mode=holo&ws=off&id=TRAN-DT01

# Giả lập cả trạm Pi (không cần phần cứng):
pip3 install websockets
python3 pi/reader_service.py --mock     # gõ: i TRAN-NV01 · a 1 · r
#   rồi mở http://localhost:8000/?mode=screen&autostart=1 và http://localhost:8000/?mode=holo
```

## 6. Trạng thái hiện tại (bàn giao từ Claude, 09/12/2026)

**Đã có (v0.1, đã chạy thử trên máy tính và trạm giả lập):** 3 chế độ Web App; luồng cắm thẻ → 3D → thuyết minh + phụ đề → câu hỏi → điểm → Bộ ba; hologram 4 góc nhìn chân hướng vào tâm, lật gương; WebSocket tới trạm; Web NFC trên Android (chưa thử máy thật); ghi số liệu xuất CSV; dịch vụ Pi (RC522, LED, còi, 3 nút A/B/C, phục vụ Web App cổng 8000); file systemd và kiosk 2 màn hình.

**Chưa thử trên thiết bị thật:** đọc thẻ RC522 và phát hiện rút thẻ; GPIO; kiosk 2 màn hình; Web NFC.

**Hạn chế đã biết:** thư viện `mfrc522` chỉ đọc tầng 1 UID của chip NTAG213 (0x88 + 3 byte) → phải kiểm tra không trùng khi đăng ký thẻ. Mô hình 3D hiện là mô hình tạm do code dựng. Nội dung 3 thẻ là mẫu do AI soạn, chưa duyệt.

**Việc tiếp theo:** xem `docs/04-ke-hoach-backlog.md`, bắt đầu từ các việc P0.
