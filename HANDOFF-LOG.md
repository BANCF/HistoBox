# Nhật ký bàn giao

Mỗi việc một mục, mục mới nhất ở cuối. Mẫu:

```
## <ngày> · <Mã việc> · <tên việc> · <người/agent>
- Trạng thái: Chờ duyệt | Đang dở | Bị chặn
- Đã làm:
- File đã sửa:
- Cách kiểm tra (thầy Bằng làm theo):
- Chưa thử trên thiết bị thật:
- Giải thích cho học sinh (3–5 câu, để HS4 hiểu và trình bày):
- Việc tiếp theo / cần ai làm gì:
- Nhận xét của thầy Bằng:
```

---

## 09/12/2026 · Khởi tạo · Bàn giao từ Claude sang Anti · Claude
- Trạng thái: Chờ duyệt
- Đã làm: thiết kế hệ thống (Pi, hologram kim tự tháp, điện thoại không cài gì); Web App v0.1 ba chế độ; dịch vụ Pi `pi/reader_service.py`; systemd, kiosk; gói 3 thẻ mẫu; tài liệu `docs/01–06`; danh mục 113 nguồn 3D/2D miễn phí.
- Cách kiểm tra: làm theo `.agent/workflows/chay-thu.md`.
- Đã thử: toàn bộ luồng trên máy tính (Chromium) và với trạm giả lập `--mock`: cắm thẻ, trả lời bằng nút B, rút thẻ, lệnh đèn/còi, cửa sổ hologram đồng bộ.
- Chưa thử trên thiết bị thật: RC522, GPIO, kiosk 2 màn hình, Web NFC trên Android, iPhone.
- Giải thích cho học sinh: Hộp HistoBox có một máy tính nhỏ Raspberry Pi. Chương trình Python trên Pi đọc mã chip trong thẻ, tra bảng để biết đó là thẻ nào, rồi báo cho trang web đang mở trên 2 màn hình qua WebSocket. Trang web vẽ mô hình 3D bằng thư viện Three.js; ở chế độ hologram nó vẽ 4 góc nhìn quanh tâm, lật gương, để khi đặt kim tự tháp mica lên, mỗi mặt phản chiếu một góc và ta thấy vật thể lơ lửng. Thuyết minh đọc từng câu và hiện phụ đề; hết thì ra câu hỏi, trả lời đúng được cộng điểm, đủ 3 thẻ liên quan được thưởng "Bộ ba lịch sử".
- Việc tiếp theo: P0 trong `docs/04-ke-hoach-backlog.md`. T03 chờ thầy Bằng gửi danh sách 9 thẻ. T01, T06 chờ linh kiện.
- Nhận xét của thầy Bằng:

## 09/12/2026 · T07 · Số liệu cho thử nghiệm lớp 7 · Antigravity
- Trạng thái: Chờ duyệt
- Đã làm:
  1. Bổ sung 2 cột `ma_buoi` và `nhom` vào CSV trong `js/logger.js` (giữ khóa `histobox_log_v1` để tương thích dữ liệu cũ, lưu mã buổi/nhóm ở `histobox_log_meta_v1` có bọc `try/catch`, dòng cũ thiếu cột mới sẽ để trống thay vì `"undefined"`, giữ BOM UTF-8 `\uFEFF`, dấu phẩy `,` và CRLF `\r\n`). Không thêm cột họ tên học sinh.
  2. Thêm 2 ô nhập "Mã buổi" và "Nhóm" cùng dòng nhắc "Chỉ nhập mã buổi và mã nhóm, không nhập họ tên học sinh." trong bảng giả lập `#sim` (`index.html`, `css/app.css`, `js/app.js`).
  3. Tạo `tools/stats.html` tự chứa trong một file HTML, không CDN, chạy trực tiếp qua `file://`: chọn một hoặc nhiều file CSV (có kéo-thả), tự tách CSV xử lý BOM UTF-8/ngoặc kép/dấu phẩy trong ô/CRLF, lọc theo `ma_buoi` và `nhom`, chỉ tính các dòng `su_kien = tra_loi`, hiện tổng quan và 3 bảng (theo thẻ, theo đội, theo nhóm) gồm số lượt, số đúng, tỉ lệ đúng (%) và thời gian trả lời TB (đổi `ms` sang giây), kèm nút xuất bảng kết quả CSV.
  4. Cập nhật `tools/README.md`, mục ghi số liệu trong `docs/02-dac-ta-he-thong.md`, đổi trạng thái T07 trong `docs/04-ke-hoach-backlog.md` thành `Chờ duyệt` và ghi `AI-LOG.md`.
- File đã sửa: `js/logger.js`, `js/app.js`, `index.html`, `css/app.css`, `tools/stats.html` (mới), `tools/README.md`, `docs/02-dac-ta-he-thong.md`, `docs/04-ke-hoach-backlog.md`, `HANDOFF-LOG.md`, `AI-LOG.md`.
- Cách kiểm tra (thầy Bằng làm theo):
  1. Chạy `python -m http.server 8000` ở gốc kho, mở `http://localhost:8000/?ws=off`, bấm "Bấm để bắt đầu", mở "Giả lập".
  2. Nhập mã buổi (VD `7A-2112`) và nhóm (VD `HistoBox`), tải lại trang để kiểm tra 2 ô vẫn giữ giá trị.
  3. Chơi giả lập 10 lượt (cắm thẻ, trả lời cả đúng và sai, rút thẻ; có thể đổi mã buổi/nhóm giữa chừng để thử bộ lọc), bấm "Xuất số liệu CSV". Mở file CSV bằng Excel kiểm tra đúng tiếng Việt và đủ 12 cột.
  4. Mở trực tiếp `tools/stats.html` bằng trình duyệt (qua `file://`, không cần mạng), chọn 1 hoặc nhiều file CSV vừa xuất, đối chiếu số lượt/đúng/tỉ lệ/giây TB theo thẻ, đội, nhóm và thử lọc theo mã buổi, nhóm; bấm "Xuất bảng kết quả CSV".
- Đã thử (tự động bằng Playwright/Chromium):
  - Tương thích dòng cũ trong `localStorage` thiếu `ma_buoi`/`nhom` → xuất ra ô trống `""` (không có `"undefined"`), xử lý đúng ô có dấu phẩy và ngoặc kép.
  - Lưu/khôi phục `logSession`/`logGroup` qua reload; chơi giả lập 10 lượt (2 mã buổi, 2 nhóm, 2 đội, 3 thẻ → 33 dòng CSV, 10 lượt `tra_loi`: 7 đúng / 10 = 70.0%, TB 1.48 giây); mở `tools/stats.html` qua `file://`, đối chiếu khớp chính xác từng số ở tổng quan, 3 bảng, bộ lọc `ma_buoi`/`nhom`, ghép nhiều file và xuất CSV tổng hợp (có BOM UTF-8 + CRLF).
  - Kiểm tra console 3 chế độ `screen`, `holo`, `phone` và `tools/stats.html`: không có lỗi JS (`pageerror = 0`), chỉ có lỗi mạng tải Google Fonts ở 3 chế độ web app khi không có mạng (đã biết, xử lý ở T11); `tools/stats.html` hoàn toàn 0 lỗi.
- Chưa thử trên thiết bị thật: mở file CSV xuất ra bằng Microsoft Excel bản thật trên Windows/macOS; chạy trên Raspberry Pi 4, RC522, GPIO, kiosk 2 màn hình, Web NFC điện thoại.
- Giải thích cho học sinh (3–5 câu, để HS4 hiểu và trình bày): Khi thử nghiệm ở lớp 7, nhóm cần so sánh kết quả giữa các buổi học và giữa các nhóm mà không ghi tên học sinh để giữ quyền riêng tư. Vì vậy, bảng giả lập có thêm ô nhập "Mã buổi" và "Nhóm", được lưu tạm trên trình duyệt và tự động gắn vào mỗi dòng sự kiện khi ghi số liệu CSV. File CSV được thêm mã nhận diện UTF-8 (BOM) ở đầu để mở bằng Excel không bị lỗi phông tiếng Việt. Trang `tools/stats.html` là một file độc lập mở thẳng trên máy không cần mạng: nó đọc file CSV, lọc đúng các dòng sự kiện `tra_loi`, rồi tự tính tỉ lệ trả lời đúng và thời gian suy nghĩ trung bình (đổi từ mili-giây sang giây) theo từng thẻ, đội và nhóm, sau đó xuất ra bảng kết quả để đưa vào báo cáo dự thi.
- Việc tiếp theo / cần ai làm gì: Thầy Bằng mở thử CSV trên Excel thật và duyệt nhánh `viec/T07-so-lieu-thu-nghiem`; HS5 dùng `tools/stats.html` cho buổi thử nghiệm lớp 7 (21–22/12).
- Nhận xét của thầy Bằng:
