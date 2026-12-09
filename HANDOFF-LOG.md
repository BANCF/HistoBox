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

## 09/12/2026 · T02 · Công cụ kiểm tra gói thẻ · Antigravity
- Trạng thái: Chờ duyệt
- Đã làm: viết công cụ `tools/validate_pack.py` bằng Python 3 thuần (không thư viện ngoài, chú thích tiếng Việt), hỗ trợ cờ `--allow-todo`. Công cụ kiểm tra cú pháp JSON, trường bắt buộc của thẻ (`card_id`, `type`, `title`, `placeholder`, `trust`, `narration`, `quiz`, `sources`), định dạng và tính duy nhất của `card_id` (`^<pack>-(NV|SK|DT)\d{2}$`), khớp `type`, giá trị `trust` (`quet_that|phuc_dung|minh_hoa`), đáp án `quiz` (đủ 3 đáp án và `answer` trong 0–2), chỉ số `at` của `hotspots`, mã thẻ trong `combos`, sự tồn tại của file `audio`/`model` (tính từ gốc kho) và đánh dấu `TODO-HS`. Mọi lỗi đều in bằng tiếng Việt kèm số dòng chính xác và mã thẻ; hợp lệ in `OK` (mã thoát 0), có lỗi thoát mã 1.
- File đã sửa: `tools/validate_pack.py` (mới), `tools/README.md`, `docs/04-ke-hoach-backlog.md`, `HANDOFF-LOG.md`, `AI-LOG.md`.
- Cách kiểm tra (thầy Bằng làm theo): mở terminal ở gốc kho chạy `python tools/validate_pack.py data/tran.json` → phải in `OK` và trả về mã thoát `0`. Thử chép `data/tran.json` ra thư mục tạm, cố tình sửa sai (xóa `sources`, đặt `answer: 3`, sai `card_id`, ghi `audio` không tồn tại, thêm `TODO-HS`, `at` lớn hơn số câu, `combos` trỏ thẻ lạ) rồi chạy lại để xem báo đúng dòng, đúng mã thẻ; thêm `--allow-todo` để kiểm tra chế độ soạn khung.
- Chưa thử trên thiết bị thật: chưa chạy trên Raspberry Pi thật (đã kiểm thử trên Windows với Python 3.11; công cụ chỉ dùng thư viện chuẩn nên tương thích Python 3 trên Pi).
- Giải thích cho học sinh (3–5 câu, để HS4 hiểu và trình bày): Khi nhóm tự viết file gói thẻ JSON cho 9 thẻ, chỉ cần gõ nhầm một mã thẻ, thiếu đáp án câu hỏi hoặc gõ sai tên file thu âm là chương trình web sẽ chạy lỗi. File `tools/validate_pack.py` giống như "người soát lỗi tự động": nó đọc file JSON, kiểm tra lần lượt từng thẻ và các bộ ba lịch sử theo đúng quy ước trong tài liệu đặc tả. Để chỉ ra đúng dòng bị sai, chương trình dùng bộ đọc `json.JSONDecoder` của Python để dò vị trí từng khóa trong văn bản gốc rồi đếm số ký tự xuống dòng trước vị trí đó. Khi tất cả đúng hết, công cụ in `OK`; còn khi đang làm khung thẻ với chữ `TODO-HS`, nhóm thêm cờ `--allow-todo` để kiểm tra cấu trúc trước.
- Việc tiếp theo / cần ai làm gì: thầy Bằng chạy thử và duyệt T02 để gộp vào `main`; sau đó có thể dùng công cụ này ngay khi làm T03 (khung 9 thẻ, chạy với `--allow-todo`).
- Nhận xét của thầy Bằng:

---

## 09/12/2026 · T05 · Công cụ canh giờ phụ đề · Antigravity
- Trạng thái: Chờ duyệt
- Đã làm: tạo công cụ một file tự chứa `tools/subtitle-timer.html` (HTML + CSS + JS thuần, không CDN, không mạng, mở trực tiếp bằng `file://`) và hướng dẫn trong `tools/README.md`. Hỗ trợ chọn file âm thanh bằng `URL.createObjectURL`, dán lời thuyết minh mỗi câu một dòng (bỏ dòng trống), nút Bắt đầu (mặc định câu 1 nhận `t = 0`, có tùy chọn tự bấm Space cho câu 1), bấm Space ghi mốc `t` làm tròn 1 chữ số thập phân (chặn cuộn trang, không kích hoạt nút đang focus hay tạm dừng `<audio>`, bỏ qua khi đang gõ trong `textarea`/ô số), tô sáng câu hiện tại và câu tiếp theo, xem trước phụ đề theo thời gian phát, nút Lùi một câu (`Backspace`), nút Làm lại từ đầu, sửa tay `t` trong bảng kết quả, kiểm tra đủ câu và `t` tăng dần, xuất đoạn JSON `"narration": [{"text": "...", "t": 0}, ...]` kèm nút Chép (`navigator.clipboard` + dự phòng chọn sẵn văn bản).
- File đã sửa: `tools/subtitle-timer.html` (mới), `tools/README.md`, `docs/04-ke-hoach-backlog.md`, `HANDOFF-LOG.md`, `AI-LOG.md`.
- Cách kiểm tra (thầy Bằng làm theo): mở trực tiếp `tools/subtitle-timer.html` bằng trình duyệt (không cần chạy server), chọn một file `.mp3` thu âm thử, dán 4–5 câu thuyết minh (có chèn vài dòng trống), bấm **Bắt đầu**, nhấn **Space** mỗi khi giọng đọc sang câu mới, thử **Backspace** lùi một câu, thử sửa tay một mốc `t` nhỏ hơn câu trước để xem báo lỗi tăng dần, sửa lại cho đúng rồi bấm **Chép JSON** và đối chiếu định dạng với trường `narration` trong `data/tran.json`.
- Đã thử: tự kiểm tra trên Chromium headless (Playwright) mở trực tiếp bằng `file://` với file âm thanh `.wav` 5 giây tạo tạm ngoài kho — tất cả luồng (chọn file, tách dòng, Space không cuộn trang / không bấm nhầm nút / không tạm dừng `<audio>`, Backspace, sửa tay `t`, cảnh báo thiếu câu / sai thứ tự, chế độ tự bấm câu 1, Làm lại từ đầu, Chép JSON + dự phòng chọn sẵn văn bản) đều đạt, không lỗi console và không có yêu cầu mạng ngoài.
- Chưa thử trên thiết bị thật: chưa thử với file `.mp3` thu âm thật của học sinh và chưa thử để học sinh lớp 7 thao tác trực tiếp trên máy tính thực tế (mục tiêu ≤ 5 phút/thẻ).
- Giải thích cho học sinh (3–5 câu, để HS4 hiểu và trình bày): Khi HistoBox phát file ghi âm của nhóm, chương trình `js/narrator.js` cần biết mỗi câu bắt đầu ở giây thứ mấy (`t`) để đổi dòng phụ đề khớp với giọng đọc. Thay vì nghe rồi ghi tay từng giây rất lâu và dễ nhầm, công cụ `tools/subtitle-timer.html` mở thẳng file âm thanh ngay trên trình duyệt bằng `URL.createObjectURL` (không cần mạng). Học sinh chỉ cần bấm Space mỗi khi giọng đọc sang câu mới; trang web tự lấy thời điểm hiện tại của thẻ `<audio>`, làm tròn 1 chữ số thập phân, kiểm tra số giây tăng dần rồi ghép thành đoạn JSON chuẩn để dán vào gói thẻ.
- Việc tiếp theo / cần ai làm gì: thầy Bằng kiểm tra và duyệt T05 trên nhánh `viec/T05-canh-gio-phu-de`; khi có file `.mp3` học sinh thu âm (khoảng 15–17/12), cho học sinh thử canh giờ thực tế cho 1 thẻ.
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

---

## 09/12/2026 · T11 · Phông chữ chạy không mạng · Antigravity
- Trạng thái: Chờ duyệt
- Đã làm:
  1. Tải 3 tệp phông **Be Vietnam Pro** định dạng WOFF2 từ kho gốc của tác giả (`https://github.com/bettergui/BeVietnamPro`, thư mục `fonts/webfonts/`, commit `804e62d81abbbcdcce5686069c69b41b8c245192` – trùng commit thượng nguồn trên `google/fonts/ofl/bevietnampro`, phiên bản 1.2) vào `vendor/fonts/`: `BeVietnamPro-Regular.woff2` (400, 38.064 byte), `BeVietnamPro-SemiBold.woff2` (600, 40.464 byte), `BeVietnamPro-ExtraBold.woff2` (800, 41.312 byte) – tổng 119.840 byte (~117 KB), kèm giấy phép gốc `vendor/fonts/OFL.txt` (SIL OFL 1.1, 4.397 byte) và `vendor/fonts/README.md`.
  2. Tạo `vendor/fonts/fonts.css` khai báo 3 khối `@font-face` (`font-weight: 400, 600, 800`, `font-display: swap`, đường dẫn tương đối `./BeVietnamPro-*.woff2`).
  3. Cập nhật `index.html`: gỡ bỏ 2 thẻ `<link>` tới `fonts.googleapis.com`, thay bằng `<link rel="stylesheet" href="vendor/fonts/fonts.css">`. Kiểm tra `tools/stats.html` và `tools/subtitle-timer.html`: cả hai đều dùng phông hệ thống `system-ui`, không dùng Google Fonts nên không cần sửa.
  4. Bổ sung ghi công phông Be Vietnam Pro (SIL OFL 1.1) vào mục **Ghi công và kê khai AI** trong `README.md`, cập nhật trạng thái T11 thành `Chờ duyệt` trong `docs/04-ke-hoach-backlog.md` và ghi `AI-LOG.md`.
- File đã sửa: `vendor/fonts/BeVietnamPro-Regular.woff2` (mới), `vendor/fonts/BeVietnamPro-SemiBold.woff2` (mới), `vendor/fonts/BeVietnamPro-ExtraBold.woff2` (mới), `vendor/fonts/OFL.txt` (mới), `vendor/fonts/fonts.css` (mới), `vendor/fonts/README.md` (mới), `index.html`, `README.md`, `docs/04-ke-hoach-backlog.md`, `HANDOFF-LOG.md`, `AI-LOG.md`.
- Cách kiểm tra (thầy Bằng làm theo):
  1. Tắt Wi-Fi/mạng hoặc mở DevTools → Network → chọn **Offline** (hoặc chặn miền `fonts.googleapis.com`, `fonts.gstatic.com`).
  2. Chạy `python -m http.server 8000` ở gốc kho, mở `http://localhost:8000/?ws=off` và `http://localhost:8000/?id=TRAN-NV01`.
  3. Trong tab Network: xác nhận không có yêu cầu nào tới Google Fonts; thấy 4 yêu cầu cục bộ `vendor/fonts/fonts.css` và 3 tệp `.woff2` đều trả mã `200`. Tab Console không có lỗi.
  4. Trong tab Console chạy `document.fonts.check('400 18px "Be Vietnam Pro"')`, `600`, `800` đều trả về `true`; kiểm tra chữ tiếng Việt có dấu ("Trần Hưng Đạo", "Đại Việt thời Trần", "Chiến thắng Bạch Đằng") hiển thị rõ ràng.
- Đã thử (tự động bằng Playwright/Chromium với `http.server` cục bộ, chặn toàn bộ request ra ngoài `localhost`/`127.0.0.1`):
  - Cả `/?ws=off` (màn chiếu + cắm thẻ `TRAN-NV01`) và `/?id=TRAN-NV01` (điện thoại): 0 request ra ngoài `localhost`, 0 lỗi console, 0 lỗi trang (`pageerror`), 0 request lỗi.
  - Cả `vendor/fonts/fonts.css` và 3 tệp `.woff2` tải mã `200`; `document.fonts` báo cả 3 độ đậm `400`, `600`, `800` của `Be Vietnam Pro` ở trạng thái `loaded`; `document.fonts.check` trả `true` cho cả 3 độ đậm với chuỗi tiếng Việt đủ dấu; ảnh chụp màn hình xác nhận hiển thị đúng nét Be Vietnam Pro và đủ dấu tiếng Việt.
- Chưa thử trên thiết bị thật: chưa thử trên Raspberry Pi 4 (Chromium kiosk), điện thoại Android/iPhone thật.
- Giải thích cho học sinh (3–5 câu, để HS4 hiểu và trình bày): Trước đây trang web HistoBox tải phông chữ "Be Vietnam Pro" từ máy chủ Google Fonts trên Internet, nên khi mang hộp HistoBox đi chấm thi hoặc dạy ở lớp không có mạng, trình duyệt sẽ báo lỗi mạng và rơi về phông mặc định. Ở việc T11, nhóm đã tải sẵn 3 tệp phông (thường 400, hơi đậm 600, rất đậm 800) ở định dạng gọn nhẹ WOFF2 từ kho chính thức của tác giả đặt vào `vendor/fonts/` kèm giấy phép mở SIL OFL 1.1. Tệp `vendor/fonts/fonts.css` dùng quy tắc `@font-face` để chỉ cho trình duyệt lấy phông ngay trên máy thay vì gọi ra mạng, còn `index.html` trỏ thẳng tới tệp CSS cục bộ đó. Nhờ vậy chữ tiếng Việt có dấu vẫn đẹp, sắc nét ngay cả khi rút hoàn toàn dây mạng.
- Việc tiếp theo / cần ai làm gì: Thầy Bằng kiểm tra và duyệt nhánh `viec/T11-phong-chu-offline` để gộp vào nhánh chính.
- Nhận xét của thầy Bằng:

---

## 09/12/2026 · T04 · Quy trình mô hình 3D · Claude + Antigravity
- Trạng thái: Chờ duyệt
- Đã làm:
  1. Tạo script tối ưu mô hình 3D `tools/optimize-model.sh` (Git Bash/Linux/Pi) và bản tương đương `tools/optimize-model.ps1` (PowerShell), ghim `@gltf-transform/cli@4.5.1`, chạy 5 bước: `dedup` → `weld` → `simplify` (mặc định `<= 45.000` tam giác) → `resize` (`<= 1024 px`) → `meshopt --level high` (không dùng Draco), in số tam giác & dung lượng trước/sau và cảnh báo nếu `>= 2 MB` hoặc `>= 50.000` tam giác.
  2. Chép bộ giải nén `vendor/three/addons/libs/meshopt_decoder.module.js` (meshoptimizer 0.18 từ Three.js r160) kèm giấy phép `vendor/three/addons/libs/MESHOPT-LICENSE.txt` (MIT) để giải nén hoàn toàn không mạng; bật `setMeshoptDecoder(MeshoptDecoder)` và hỗ trợ trường tùy chọn `holo_scale` (số > 0, mặc định `1`) trong `js/scene.js` (giữ bán kính camera chuẩn trước khi nhân để phóng to/thu nhỏ rõ rệt) và kiểm tra `holo_scale` trong `tools/validate_pack.py`.
  3. Chạy thử `bash tools/optimize-model.sh` với mô hình mẫu `ToyCar.glb` (CC BY 4.0, `KhronosGroup/glTF-Sample-Assets`, lưu ngoài kho rồi xóa): **108.936 → 43.196 tam giác**, **5,17 MB → 2,69 MB** (2.821.524 byte; cảnh báo `>= 2 MB` kích hoạt đúng vì mẫu có 8 ảnh PNG bề mặt).
  4. Kiểm thử tải mô hình đã nén Meshopt (`holo_scale: 1.2`) qua Playwright/Chromium cục bộ ở cả 3 chế độ (`screen`, `holo`, `phone`): 0 lỗi console, 0 cảnh báo fallback, 0 lỗi trang, 0 request lỗi; xác nhận WebGL vẽ đúng lưới thật của file `.glb` (86.392 tam giác/khung hình ở `screen`/`phone` do pass transmission, 345.568 tam giác/khung hình qua 4 ô ở `holo`). FPS tham khảo đo bằng `requestAnimationFrame` trong 3 giây trên headless Chromium (SwiftShader phần mềm, Windows): `screen` 5,9 FPS · `holo` 8,0 FPS · `phone` 18,3 FPS. Đã xóa toàn bộ file thử tạm sau kiểm thử.
  5. Cập nhật tài liệu (`docs/02-dac-ta-he-thong.md`, `README.md`, `tools/README.md`, `docs/04-ke-hoach-backlog.md`, `AI-LOG.md`). Không sửa `pi/`.
  6. Bổ sung bước nén ảnh bề mặt WebP (`webp --quality 80`, quy trình 6 bước `[1/6]–[6/6]`) và tham số tùy chọn thứ 4 `canh_anh_toi_da` (mặc định `1024`) vào `tools/optimize-model.sh`, `tools/optimize-model.ps1` và `tools/README.md`. Chạy tối ưu mô hình thật `assets/models/nguon/coc-bach-dang-1288-goc.glb` (giữ nguyên file gốc) → `assets/models/TRAN-SK01.glb`: **1.432.002 → 42.912 tam giác**, **54,46 MB (57.108.240 byte) → 0,59 MB (619.260 byte)** (đạt ngưỡng `< 2 MB` và `< 50.000` tam giác ngay ở mức 1024 px). Cập nhật `model` và `credit` cho thẻ `TRAN-SK01` trong `data/tran.json` (`python tools/validate_pack.py data/tran.json` → `OK`). Kiểm thử bằng `http.server` + Playwright/Chromium (headless, SwiftShader trên Windows): `?mode=holo&ws=off&id=TRAN-SK01` và `?id=TRAN-SK01` đều tải `TRAN-SK01.glb` HTTP 200, 0 lỗi console, 0 lỗi trang, vẽ đúng lưới thật (171.648 tam giác/khung hình ở `holo`, 42.912 ở `phone`); FPS tham khảo 3 giây trên máy tính: **`holo` 18,69 FPS · `phone` 60,0 FPS** (FPS trên Raspberry Pi 4 chưa đo). Ảnh chụp kiểm tra lưu tại `assets/models/nguon/_kiem-tra-holo-TRAN-SK01.png` (cọc chiếm ~61% chiều cao ô hologram; do dáng mảnh có thể cân nhắc `holo_scale: 1.25–1.3` nếu muốn nổi rõ hơn trên mica).
- File đã sửa: `tools/optimize-model.sh` (mới), `tools/optimize-model.ps1` (mới), `vendor/three/addons/libs/meshopt_decoder.module.js` (mới), `vendor/three/addons/libs/MESHOPT-LICENSE.txt` (mới), `assets/models/TRAN-SK01.glb` (mới), `data/tran.json`, `js/scene.js`, `tools/validate_pack.py`, `docs/02-dac-ta-he-thong.md`, `docs/04-ke-hoach-backlog.md`, `README.md`, `tools/README.md`, `HANDOFF-LOG.md`, `AI-LOG.md`.
- Cách kiểm tra (thầy Bằng làm theo):
  1. Tải bản glTF/glb của mô hình **Cọc Bạch Đằng năm 1288** trên Sketchfab (xem liên kết trong `docs/tai-nguyen/nguon-3d-2d.csv`).
  2. Chạy `bash tools/optimize-model.sh <file tải về> assets/models/TRAN-SK01.glb` (hoặc trên PowerShell: `.\tools\optimize-model.ps1 <file tải về> assets\models\TRAN-SK01.glb`), kiểm tra kết quả đạt `< 2 MB` và `< 50.000` tam giác.
  3. Điền `"model": "assets/models/TRAN-SK01.glb"` và `"credit": "Cọc Bạch Đằng năm 1288 – Atlantic Truong, Sketchfab, CC BY 4.0"` vào thẻ `TRAN-SK01` trong `data/tran.json` (có thể thêm `"holo_scale"` nếu muốn phóng to/thu nhỏ trên kim tự tháp), rồi chạy `python tools/validate_pack.py data/tran.json` để xác nhận `OK`.
  4. Chạy `python -m http.server 8000` và mở kiểm tra cả 3 chế độ: `http://localhost:8000/?ws=off` (cắm `TRAN-SK01`), `http://localhost:8000/?mode=holo&ws=off&id=TRAN-SK01`, `http://localhost:8000/?id=TRAN-SK01`.
- Chưa thử trên thiết bị thật: FPS trên Raspberry Pi 4 chưa đo; chưa thử chạy thực tế trên Pi 4 (Chromium kiosk), kim tự tháp mica thật và điện thoại thật.
- Giải thích cho học sinh (3–5 câu, để HS4 hiểu và trình bày): Mô hình 3D tải từ mạng hoặc quét thật thường nặng hàng chục MB và có hàng trăm nghìn tam giác, khiến máy tính nhỏ Raspberry Pi 4 tải chậm hoặc giật hình. Công cụ `tools/optimize-model.sh` tự động gộp phần trùng, giảm số tam giác xuống dưới 45 nghìn, thu nhỏ ảnh bề mặt tối đa 1024 px rồi nén hình học bằng chuẩn Meshopt để file gọn nhẹ hơn nhiều. Khi mở trang web, bộ giải nén `meshopt_decoder.module.js` đặt sẵn trong thư mục `vendor/` giúp Three.js mở file `.glb` ngay cả khi không có Internet. Ngoài ra, mỗi thẻ có thêm tùy chọn `holo_scale` để phóng to hoặc thu nhỏ mô hình cho vừa đẹp bên trong kim tự tháp mica.
- Việc tiếp theo / cần ai làm gì: Thầy Bằng tải file Cọc Bạch Đằng từ Sketchfab, chạy `tools/optimize-model.sh`, điền `model` + `credit` vào `TRAN-SK01`, đo FPS thực tế trên Raspberry Pi 4 khi có máy, rồi duyệt gộp nhánh `viec/T04-mo-hinh-3d`.
- Nhận xét của thầy Bằng:
