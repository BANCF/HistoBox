# 04 – Lộ trình và danh sách việc

Trạng thái: `Chưa làm` → `Đang làm` → `Chờ duyệt` → `Xong`. Agent cập nhật cột trạng thái khi bắt đầu và kết thúc mỗi việc.

## Lộ trình đến 25/12/2026

| Ngày | Học sinh, giáo viên | Agent (Antigravity) |
|---|---|---|
| 09–10/12 | Chốt đội 5 em lớp 7–9, đặt linh kiện, hẹn GV Lịch sử, xin tiết thử nghiệm | T02, T03, T05 |
| 11–13/12 | Viết lời thuyết minh, câu hỏi 9 thẻ; chơi thử luật bằng thẻ giấy; phát phiếu khảo sát nhu cầu | T04, T07 |
| **14/12** | **GV Lịch sử duyệt đợt 1** | T08 |
| 12–15/12 | Linh kiện về: cài Pi, đấu dây | **T01**, T06 (cùng em phụ trách phần cứng) |
| 15–17/12 | Thu âm, chụp ảnh, tìm hoặc quét mô hình 3D; cắt mica, làm hộp | T09, T10, T11 |
| **18/12** | **Đăng ký tên dự án** · **GV duyệt đợt 2** | T12 (chỉ khi P0 đã xong) |
| 19–20/12 | Lắp ráp, chơi thử nội bộ | Sửa lỗi · **đóng băng tính năng tối 20/12** |
| 21–22/12 | **Thử nghiệm lớp 7** (nhóm đọc SGK so với nhóm chơi HistoBox, kiểm tra 10 câu) | Chỉ trực sửa lỗi, xuất số liệu |
| 23–24/12 | Viết thuyết minh, quay video, in 5 bộ, chép USB | Hỗ trợ số liệu, ảnh chụp màn hình |
| **25/12 trước 16h00** | **Nộp hồ sơ** | — |

## Danh sách việc cho agent

### P0 – phải xong trước 19/12

**T01 · Kiểm thử phần cứng thật trên Pi** · Trạng thái: Chưa làm · Cần: Pi + RC522 + LED + còi + nút đã đấu
- Viết `pi/test_hw.py`: lần lượt bật từng màu LED, bíp còi, chờ bấm từng nút, đọc UID liên tục và in thời điểm cắm/rút.
- Chạy cùng em phụ trách phần cứng; sửa `CardReader.detect` nếu thẻ để yên bị báo rút hoặc đọc chập chờn.
- Xong khi: UID in ổn định; rút thẻ được báo trong ≤ 0,6 giây; để thẻ yên 5 phút không có `remove` giả; LED, còi, 3 nút đúng chân; kết quả ghi vào `HANDOFF-LOG.md`.

**T02 · Công cụ kiểm tra gói thẻ** · Xong
- `tools/validate_pack.py <file.json> [--allow-todo]`, Python thuần.
- Báo lỗi: thiếu trường bắt buộc; `card_id` sai dạng hoặc trùng; `answer` ngoài 0–2 hoặc không đủ 3 đáp án; `combos` trỏ tới thẻ không có; thiếu `sources`; khai báo `audio`/`model` mà file không tồn tại; còn `TODO-HS` (trừ khi `--allow-todo`); `at` của điểm nhấn vượt số câu.
- Xong khi: chạy với `data/tran.json` báo OK; cố tình làm sai từng lỗi thì báo đúng dòng, đúng thẻ, bằng tiếng Việt.

**T03 · Khung gói 9 thẻ** · Chưa làm · Chặn bởi: thầy Bằng gửi danh sách 9 thẻ và 3 bộ ba
- Dùng quy trình `/them-the`. Nội dung để `TODO-HS`, giữ nguyên 3 thẻ mẫu tới khi học sinh thay.
- Xong khi: `validate_pack.py --allow-todo` OK; bảng giả lập hiện đủ 9 thẻ; mô hình tạm hợp với loại thẻ.

**T04 · Quy trình mô hình 3D** · Chờ duyệt (đã có Cọc Bạch Đằng cho TRAN-SK01, Trần Hưng Đạo cho TRAN-NV01; còn đo FPS trên Pi thật)
- `tools/optimize-model.sh <vào.glb> <ra.glb>`: dùng `gltf-transform` (npx) để giảm tam giác, nén Meshopt hoặc Draco, thu nhỏ ảnh bề mặt về 1024 px. Nếu dùng Draco hoặc Meshopt thì chép bộ giải nén vào `vendor/` và bật trong `GLTFLoader`.
- Thêm trường tùy chọn `holo_scale` (mặc định 1) cho từng thẻ.
- Thử với mô hình "Cọc Bạch Đằng năm 1288" (CC BY, xem `docs/tai-nguyen/nguon-3d-2d.csv`), ghi `credit`.
- Xong khi: file ra < 2 MB, < 50 nghìn tam giác; hiện đúng ở cả 3 chế độ; Pi giữ được hình mượt (ghi số khung hình/giây đo được).

**T05 · Công cụ canh giờ phụ đề** · Xong
- `tools/subtitle-timer.html` (chạy không mạng): mở file mp3 và dán lời thuyết minh; bấm phím Space mỗi khi giọng đọc sang câu mới; xuất đoạn JSON `narration` có `t` để dán vào gói thẻ.
- Xong khi: một học sinh làm được cho một thẻ trong 5 phút mà không cần sửa code.

**T06 · Kiosk 2 màn hình trên Pi thật** · Chưa làm · Cần: Pi + 2 màn hình
- Kiểm tra `pi/kiosk.sh` trên X11; chỉnh vị trí cửa sổ, ẩn con trỏ chuột, tắt thông báo khôi phục phiên của Chromium.
- Viết phương án dự phòng vào `README.md`: Pi chạy `?mode=holo`, laptop chạy `?mode=screen&ws=ws://<IP Pi>:8765`.
- Xong khi: bật nguồn, sau ≤ 60 giây hai màn hình đúng chế độ, có tiếng, cắm thẻ hai màn cùng đổi.

**T07 · Số liệu cho thử nghiệm lớp 7** · Xong
- Logger: thêm mã buổi và nhóm thử nghiệm (nhập ở bảng giả lập); CSV mở bằng Excel đúng tiếng Việt.
- Trang `?mode=stats` (hoặc `tools/stats.html` đọc CSV): tỉ lệ đúng theo thẻ, theo đội, thời gian trả lời trung bình.
- Xong khi: chơi giả lập 10 lượt, xuất CSV, trang thống kê ra đúng số.

### P1 – làm sau P0, trước 20/12

**T08 · Bản điện thoại chạy không mạng và đăng GitHub Pages** · Chưa làm
- Service worker lưu sẵn trang, gói thẻ, mô hình, âm thanh sau lần mở đầu.
- `tools/qr.html`: tạo và in QR cho từng thẻ (thư viện QR chép vào `vendor/`).
- Hướng dẫn đăng GitHub Pages và định dạng URL ghi chip trong `README.md`.
- Xong khi: mở thẻ lần 2 khi tắt mạng vẫn chạy; QR quét ra đúng thẻ.

**T09 · Đăng ký thẻ bằng giao diện web** · Chưa làm · Phụ thuộc: T01
- Trạm nhận lệnh `{"cmd":"map","uid":"…","card":"…"}` và ghi `pi/cards_map.json`. Trang `?mode=workshop`: hiện UID vừa cắm, chọn mã thẻ, bấm lưu, cảnh báo UID trùng.
- Cập nhật mục giao thức trong `docs/02`.
- Xong khi: đăng ký được 9 thẻ mà không phải sửa file bằng tay.

**T10 · Tinh chỉnh hologram** · Chưa làm
- Phím `+`/`−` chỉnh cỡ mô hình, phím mũi tên dịch tâm; lưu trong localStorage (bọc try/catch).
- Tăng độ sáng, độ tương phản vật liệu ở chế độ hologram; viền mô hình sáng hơn trên nền đen.
- Xong khi: chỉnh được cho vừa kim tự tháp 21 cm trên màn 20 inch; tắt mở lại vẫn giữ.

**T11 · Phông chữ chạy không mạng** · Xong
- Chép phông Be Vietnam Pro (giấy phép SIL OFL) vào `vendor/fonts/`, bỏ liên kết Google Fonts.

### P2 – chỉ khi P0 xong trước 18/12

**T12 · Luật "Dòng thời gian"** · Chưa làm
- Ô đặc biệt: đội cắm 3 thẻ đang giữ theo thứ tự `year_sort` tăng dần; đúng thì cộng điểm. Cần thầy Bằng duyệt luật trước khi làm.

**T13 · Đọc UID đầy đủ 7 byte** · Chưa làm
- Bổ sung chống va chạm tầng 2 cho NTAG215 hoặc đọc bản ghi NDEF ngay trên trạm, để hết rủi ro trùng UID.

### Đã cắt khỏi bản thi (không làm)
AR trên điện thoại · Wi-Fi/MQTT nhiều trạm · phụ đề chạy từng chữ · ESP32.

## Việc của học sinh và giáo viên (agent không làm thay)
- Viết lời thuyết minh, câu hỏi, nguồn trích dẫn cho 9 thẻ; GV Lịch sử duyệt 2 đợt.
- Thu âm giọng đọc; chụp ảnh; tìm, quét hoặc chọn mô hình 3D.
- Đấu dây, làm hộp, cắt mica, in thẻ, dán và ghi chip.
- Thiết kế bàn cờ, chơi thử luật bằng thẻ giấy.
- Khảo sát nhu cầu, thử nghiệm lớp 7, viết thuyết minh, quay video.
