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

---

## 10/12/2026 · Thẻ & Mô phỏng · Công cụ tạo thẻ offline, quy chuẩn thẻ & mô phỏng cắm thẻ Sát Thát · Antigravity
- Trạng thái: Chờ duyệt
- Đã làm:
  1. **Xử lý phôi thẻ 300 DPI & tài nguyên Sát Thát (`assets/img/`):** làm sạch vết vá nền giấy dó trên phôi `front-frame-69x94mm.png`, chép `back-69x94mm.png`, tách tranh `sat-that-art.png`, `hung-vuong-art.png`, tách chữ thư pháp `殺韃` phát sáng nền trong suốt `sat-that-holo.png` cho chiếu Hologram, và xuất thẻ thành phẩm `assets/img/cards/TRAN-SK02.png`, `VL-NV01.png`, `back.png`; đóng gói thêm `tools/card-kit-assets.js` để mở thẳng qua `file://` không bị chặn CORS khi xuất ảnh.
  2. **Bộ sinh mã QR offline (`vendor/qrcode/qrcode-gen.js`, MIT):** chuẩn ISO/IEC 18004 (Byte UTF-8, Reed-Solomon GF(256) đã đối chiếu đúng test vector chuẩn, 8 mặt nạ tối ưu, vẽ canvas và xuất SVG).
  3. **Xưởng tạo thẻ & dàn trang in A4 không mạng (`tools/card-studio.html`):** đọc `data/*.json` hoặc bộ 5 thẻ mẫu sẵn; tách 3 biểu tượng riêng cho `NV`/`SK`/`DT`; đồng bộ mã `card_id` góc phải dưới; tự sinh mã QR thật góc trái dưới; hỗ trợ tải ảnh minh họa hoặc tự gõ thư pháp; xuất từng thẻ PNG 300 DPI (`69×94 mm` tràn lề hoặc `63×88 mm` bo góc) và dàn trang **A4 (3×3 = 9 thẻ/trang)** có vạch cắt, mặt sau đảo cột khớp in 2 mặt.
  4. **Cập nhật quy chuẩn thiết kế thẻ & trường dữ liệu:** bổ sung mục **4b** và các trường tùy chọn (`era`, `century`, `seal`, `teaser`, `art_image`, `card_image`, `holo_image`) vào `docs/02-dac-ta-he-thong.md` (cập nhật vị trí QR lên mặt trước); mở rộng `tools/validate_pack.py` kiểm tra các trường mới; thêm metadata in thẻ vào `data/tran.json` (không sửa nội dung lịch sử) và tạo gói trình diễn `data/demo-satthat.json`.
  5. **Hỗ trợ chiếu ảnh Hologram 2D & mô phỏng cắm thẻ thật Sát Thát:** nâng cấp `js/scene.js` tự chiếu `holo_image` / `art_image` thành tấm hologram phát sáng quay 360° kèm vòng đế trên cả 3 chế độ (`screen`, `holo`, `phone`); hiện ảnh thẻ thật trong bảng giả lập `#sim` (`js/app.js`, `css/app.css`, `index.html`); tạo trang mô phỏng độc lập offline `tools/demo-cam-the.html` cho phép kéo thả/cắm thẻ thật Sát Thát vào khe RC522, bật LED + tiếng bíp, chiếu chữ `殺韃` nổi trong kim tự tháp mica và mở chế độ **Chiếu 4 mặt thật (Pepper's Ghost)** toàn màn hình.
- File đã sửa / thêm mới: `vendor/qrcode/qrcode-gen.js`, `vendor/qrcode/LICENSE.txt`, `assets/img/card-kit/*`, `assets/img/art/*`, `assets/img/cards/*`, `tools/card-kit-assets.js`, `tools/card-studio.html`, `tools/demo-cam-the.html`, `tools/validate_pack.py`, `tools/README.md`, `docs/02-dac-ta-he-thong.md`, `data/tran.json`, `data/demo-satthat.json`, `js/scene.js`, `js/app.js`, `index.html`, `css/app.css`, `AI-LOG.md`, `HANDOFF-LOG.md`.
- Cách kiểm tra (thầy Bằng làm theo):
  1. Nháy đúp mở thẳng `tools/card-studio.html` (không cần mạng/server): thử chọn thẻ `Sát Thát`, đổi chữ/URL gốc, mở `data/tran.json`, bấm tải ảnh thẻ 300 DPI và xuất trang A4 mặt trước / mặt sau.
  2. Nháy đúp mở thẳng `tools/demo-cam-the.html`: kéo thả (hoặc bấm nút) cắm thẻ **Sát Thát** vào khe HistoBox → kiểm tra thẻ chìm 1/3 vào khe, LED chuyển xanh lá + tiếng bíp, chữ `殺韃` phát sáng trong kim tự tháp, bấm **Sang câu hỏi** rồi nhấn nút **B** trên thân hộp, bấm **Chiếu 4 mặt thật** để xem 4 ô lật gương.
  3. Chạy `python tools/validate_pack.py data/tran.json` và `python tools/validate_pack.py data/demo-satthat.json` → cả hai báo `OK`.
  4. Chạy `python -m http.server 8000` rồi mở `http://localhost:8000/?ws=off&pack=data/demo-satthat.json` và `http://localhost:8000/?mode=holo&ws=off&pack=data/demo-satthat.json&id=TRAN-SK02` để xem chiếu 3D/Hologram `殺韃` ngay trong Web App chính.
- Đã thử (tự động bằng Playwright/Chromium, 0 lỗi console, 0 lỗi trang, 0 request mạng ngoài): `tools/card-studio.html` (`file://`, nạp `data/tran.json`, xuất PNG không dính lỗi CORS), `tools/demo-cam-the.html` (`file://`, cắm thẻ, trả lời đúng nút B, chiếu 4 mặt Pepper's Ghost), Web App chính (`screen` + `holo` với `data/demo-satthat.json`), và đối chiếu bộ sinh QR với test vector chuẩn ISO/IEC 18004 (Reed-Solomon + BCH Format Info).
- Chưa thử trên thiết bị thật: in giấy A4 2 mặt thực tế tại tiệm in, quét QR trên thẻ in thật bằng camera điện thoại thật, đặt kim tự tháp mica thật lên màn hình và chạy trên Raspberry Pi 4 thật.
- Giải thích cho học sinh (3–5 câu, để HS4 hiểu và trình bày): Thay vì ghép tay từng thẻ trên phần mềm thiết kế, công cụ `tools/card-studio.html` tự đọc danh sách thẻ từ file JSON, ghép ảnh vào phôi 300 DPI, tự sinh mã QR chuẩn ISO/IEC 18004 mà không cần mạng và sắp sẵn 9 thẻ lên trang A4 có vạch cắt. Khi một thẻ chưa có mô hình 3D `.glb`, chương trình `js/scene.js` vẫn có thể chiếu trực tiếp ảnh nền trong suốt (`holo_image`, như chữ Sát Thát `殺韃`) lên sân khấu 3D và 4 ô hologram lật gương. Ngoài ra, trang `tools/demo-cam-the.html` mô phỏng trực quan thao tác kéo thẻ thật cắm vào khe đọc RC522, bật đèn LED, còi bíp và chiếu chữ Sát Thát trong kim tự tháp mica để cả nhóm trình diễn và quay video dự thi ngay cả khi chưa có hộp phần cứng.
- Việc tiếp theo / cần ai làm gì: Thầy Bằng kiểm tra trên trình duyệt và duyệt nhánh `viec/the-va-mo-phong-cam-the`; khi có danh sách 9 thẻ gói Trần (`T03`), nạp file JSON vào `tools/card-studio.html` để xuất bộ A4 đi in thử.
- Nhận xét của thầy Bằng:

## 11/12/2026 · Phần cứng · Hướng dẫn lắp ráp + video, tổng kết trạng thái · Claude + Antigravity
- Trạng thái: Chờ duyệt (chưa commit, đang nằm chung nhánh `viec/the-va-mo-phong-cam-the` với việc "Thẻ & Mô phỏng" ở mục trên)
- Đã làm:
  1. `docs/07-lap-rap-phan-cung.md`: hướng dẫn lắp ráp từng bước cho thầy Bằng và HS3 – an toàn, danh sách linh kiện, bảng 40 chân Pi, nối RC522, đăng ký thẻ, LED RGB, còi qua S8050, 3 nút, kim tự tháp mica (hình thang 21 / 3,5 / cao 14,85 cm, úp ngược), bố trí hộp, chạy và nghiệm thu, bảng lỗi hay gặp. Sơ đồ chân khớp `pi/reader_service.py`.
  2. Video `docs/video/huong-dan-lap-rap.mp4` (3 phút 59 giây, 1920×1080, H.264, 15 MB, chỉ phụ đề, không giọng): Claude viết kịch bản `docs/video/kich-ban-lap-rap.md` (15 cảnh); Antigravity dựng hoạt hình `docs/video/lap-rap.html` (HTML + SVG thuần, `?t=<giây>` để tua); Claude soát từng dây ở cuối các cảnh đấu dây và quay thành MP4 bằng Playwright + ffmpeg.
  3. Cài thêm trên máy thầy: gói Python `imageio-ffmpeg` (có sẵn ffmpeg) để xuất MP4.
  4. Chạy thử Web App với gói `data/demo-satthat.json` (màn chiếu + hologram `TRAN-SK02`): 0 lỗi console.
- File đã thêm: `docs/07-lap-rap-phan-cung.md`, `docs/video/kich-ban-lap-rap.md`, `docs/video/lap-rap.html`, `docs/video/huong-dan-lap-rap.mp4`, `docs/video/_kiem-tra/` (ảnh tự kiểm tra của Antigravity, có thể xóa).
- Cách kiểm tra (thầy Bằng làm theo): mở `docs/video/huong-dan-lap-rap.mp4`; đối chiếu bảng chân trong video với `docs/07` mục 2. Muốn sửa video: sửa `docs/video/lap-rap.html` rồi nhờ Claude quay lại.
- Chưa thử trên thiết bị thật: toàn bộ hướng dẫn lắp ráp và video là theo thiết kế, CHƯA lắp thử. Thứ tự chân S8050 (E–B–C) phải tra bảng dữ liệu theo mã in trên thân. Điện trở 1 kΩ cho chân B là linh kiện mới bổ sung, chưa có trong bảng giá `docs/02` mục 6.
- Giải thích cho học sinh: File docs/07 là "bản vẽ lắp ráp": mỗi dây từ module nào cắm vào chân số mấy của Pi, lắp xong phần nào thì chạy lệnh thử phần đó. Video minh họa lại đúng các bước ấy bằng hình động để cả nhóm xem trước khi cầm linh kiện thật. Số chân trong video và trong code phải giống hệt nhau; nếu đổi chân thì sửa cả ba nơi: code, docs/07 và trang lap-rap.html.

## 12/12/2026 · Thẻ · Làm lại công cụ tạo thẻ cho thẻ PVC NTAG215 54 × 85,6 mm · Claude
- Trạng thái: Chờ duyệt (chưa commit, nằm chung nhánh `viec/the-va-mo-phong-cam-the`)
- Lý do: thầy Bằng đổi sang thẻ PVC NTAG215 cỡ thẻ ATM; bản cũ của `tools/card-studio.html` xuất khổ 63 × 88 mm, cắt mất viền hai bên, chữ mô tả không chân, QR nằm trong ô trắng và trỏ sai địa chỉ, khác thiết kế gốc (`satthat.png`, `hungvuong.png`).
- Đã làm:
  1. Viết lại toàn bộ phần vẽ thẻ trong `tools/card-studio.html` theo `docs/02` mục 4b: decal cắt 53 × 84,6 mm (626 × 999 px, bo góc R2,7), file in có tràn lề 1,5 mm = 56 × 87,6 mm (662 × 1035 px), dọc. Bố cục từ trên xuống: loại thẻ | "Chủ đề" | Thế kỷ → Triều đại → khung tranh + dấu → Tên thẻ → hoa sen → QR 14 mm in thẳng trên giấy + mô tả chữ có chân nghiêng → `card_id`.
  2. Họa tiết cắt ghép từ phôi gốc 300 DPI, giữ đúng kích thước thật; viền rút ngắn bằng cách bỏ đúng số chu kỳ hoa văn (đo được 35 px ngang, 38 px dọc) nên không méo, không đứt. Mặt sau thu đều phần ruột, giữ đủ bản đồ, Hoàng Sa, Trường Sa.
  3. Dàn A4 decal 3 × 3, ô cách nhau 4 mm, vạch cắt nằm ngoài tràn lề, mặt trước và mặt sau in 2 tờ riêng (bỏ lật gương). Đổi tên file xuất (`_MatTruoc_56x87.6mm_300DPI.png`, `_WebApp_53x84.6mm.png`, `HistoBox_MatSau_56x87.6mm_300DPI.png`). Công cụ báo cỡ chữ mô tả thực tế (pt).
  4. Xuất lại `assets/img/cards/TRAN-SK02.png`, `VL-NV01.png`, `back.png` (626 × 999, QR trỏ `https://bancf.github.io/HistoBox/?id=...`), cập nhật 2 ảnh nhúng trong `tools/card-kit-assets.js`; `tools/demo-cam-the.html` đổi tỉ lệ thẻ và nhãn NTAG215.
  5. Cập nhật `docs/02` mục 4b (662 × 1035 px, cỡ chữ, phông, cách ghép họa tiết) và `tools/README.md`.
- Cách kiểm tra: mở `tools/card-studio.html` bằng trình duyệt; xem 5 thẻ mẫu và mặt sau; bấm "Xuất A4 Mặt trước", in thử 1 tờ giấy thường ở Actual size, đo đường cắt đúng 53 × 84,6 mm; đặt lên phôi PVC xem vừa chưa; quét QR bằng điện thoại.
- Đã kiểm tra: Playwright, 0 lỗi console; kích thước file xuất đúng (662 × 1035, 626 × 999, A4 2480 × 3508); soi phóng to các chỗ ghép viền.
- Bổ sung cùng ngày (thầy Bằng duyệt tải phông): thêm phông **Noto Serif** (bản biến thiên, chữ đứng + nghiêng, SIL OFL 1.1, tải từ `github.com/google/fonts/ofl/notoserif`) vào `vendor/fonts/` + khai báo trong `fonts.css` + `README.md`; công cụ chủ động nạp phông trước khi vẽ canvas. Đã xuất lại 3 ảnh `assets/img/cards/*` bằng phông mới.
- Bổ sung lần 2 cùng ngày (thầy Bằng: bản trên "lệch hẳn" so với `filemau.png`, `mattruoc.png`, `matsau.png`): bỏ cách cắt ghép phôi 69 × 94; tách phôi khung và mặt sau thẳng từ `filemau.png` (3 ô 686 × 1059 = khổ thẻ 58 × 89,6 mm có tràn lề 2 mm), khoét ô tranh trong suốt (chỉ khoét ô vuông xám, giữ hoa văn góc). Tọa độ chữ lấy theo ảnh mẫu (hằng `L`), sửa 2 chỗ lệch của ảnh mẫu: QR thẳng hàng với khung mô tả và chữ mô tả nằm gọn trong khung; chữ mô tả đứng như `mattruoc.png`; QR 12 mm như ảnh mẫu. Đã so chồng từng 50 px với ô mặt trước của `filemau.png`. Bỏ 2 phôi 69 × 94 khỏi `tools/card-kit-assets.js` (file gốc vẫn ở `assets/img/card-kit/`). Xuất lại `assets/img/cards/*`.
- Bổ sung lần 3 (thầy Bằng: mặt sau bị thu bé, trống đồng phải sát viền như `matsau.png`): mặt sau vẽ lại từ `matsau.png` ở tỉ lệ 1:1, cắt bớt hai bên thay vì thu nhỏ; ô góc chỉ giữ hoa văn vàng để không lộ mảng nền lệch màu. Bỏ phôi `back-ntag215-58x89.6mm.png` (bản thu nhỏ tách từ filemau). → Thầy Bằng không duyệt bản cắt hai bên (hỏng bố cục, cụt chữ Hoàng Sa). Lần 4: dùng NGUYÊN `matsau.png`, co đều cho vừa bề ngang, lề đỏ dư trên/dưới; tắt mặc định biểu tượng NFC. VIỆC MAI: thầy Bằng sửa tiếp thiết kế (có thể vẽ lại mặt sau đúng tỉ lệ 686 × 1059 px).
- Chưa kiểm tra: CHƯA in thử trên decal thật và CHƯA quét QR bằng điện thoại (máy này không có bộ giải mã QR). QR 12 mm nhỏ hơn mức 14 mm khuyến nghị trước đó, cần quét thử khi in. Chữ mô tả khoảng 4,6 pt với mô tả 130 ký tự (ngang ảnh mẫu), cần in thử xem có đọc được không.
- Giải thích cho học sinh: Thẻ in ở 300 điểm ảnh mỗi inch, nên 1 mm = 11,8 điểm ảnh. Thẻ mới hẹp hơn mẫu cũ, nên thay vì bóp méo cả tấm, công cụ cắt các góc và hoa văn ra rồi ghép lại, bỏ bớt vài "mắt" hoa văn lặp ở giữa cạnh cho vừa. Phần tràn lề 1,5 mm là phần màu in lố ra ngoài đường cắt để cắt lệch một chút cũng không lộ viền trắng.

### Cập nhật 13/12/2026 – Claude: Lán Mường Phăng, cờ sáu chữ vàng, cánh tay Sát Thát (CHỜ THẦY XEM, CHỜ GV SỬ DUYỆT)
- 3 mô hình mới, đều kiểu giống thật, đặt trong `assets/models/nguon/_blender/` kèm ảnh `*-xem-truoc.png`:
  - `lan-muong-phang.glb` (Võ Nguyên Giáp): lán tranh, tảng đá có cửa hầm, cây lá thật; 12.760 tam giác, 1,55 MB.
  - `co-sau-chu-vang.glb`: cờ đỏ thêu 破強敵報皇恩, bay phấp phới (hoạt cảnh khóa hình lặp 2 giây); 6.058 tam giác, 0,48 MB.
  - `canh-tay-sat-that.glb`: cẳng tay lấy từ bản quét người thật "Generic Man" (Scanlab, CC BY 4.0, Claude tải về có phép thầy), xăm 殺韃; 37.300 tam giác, 0,34 MB.
- Script chạy lại được: `tools/blender/lan_muong_phang.py`, `co_sau_chu_vang.py`, `canh_tay_sat_that.py`. Bảng dữ kiện: `docs/tai-nguyen/*-su-lieu.md`. Nguồn: `NGUON.md`, `_vat-lieu/NGUON-CC0.txt`. Bảng tổng: `KIEM-SOAT.md`.
- Đã thử: holo + điện thoại qua `data/_xem-sa-ban.json` (XEM-DT02, XEM-SK02, XEM-SK03), không lỗi. Chưa gắn thẻ nào, chưa thử trên thiết bị thật.
- Thêm **trống đồng Đông Sơn** (`assets/models/nguon/trong-dong-dong-son-nen.glb`, Sketchfab ndnguyen3d, CC BY 4.0): bản gốc màu xanh đen + vàng kiểu đồ lưu niệm, đã tô lại màu đồng thau có gỉ (`tools/blender/trong_dong_that.py`); 9.712 tam giác, 1,14 MB. Thẻ xem thử XEM-DT03. Chưa thử trong app.

### Cập nhật 13/12/2026 – Claude: sa bàn Bạch Đằng kiểu giống thật (CHỜ THẦY XEM)
- Bản nhẹ (mô hình xoay) dựng lại bằng ảnh thật CC0: cỏ, bùn lòng sông, đá vôi; tán rừng và sú vẹt vẽ theo kiểu ảnh chụp từ trên cao; nước phù sa có gợn sóng; thuyền vân gỗ, buồm cót tre; bộ binh là hình người nhỏ.
- Mọi vật liệu được nướng về vài ảnh (`nuong_tai_cho()` mới trong `tools/blender/vat_lieu_that.py`): 44.625 tam giác, 1,56 MB sau nén, 0 lần thuyền nằm trên cạn.
- Chưa làm: video 36 s chưa dựng lại bằng vật liệu mới. Chưa xem trên web app (máy chủ web chưa bật lại), chưa thử trên thiết bị thật.

### Cập nhật 13/12/2026 – Claude: chuyển mô hình 3D sang kiểu giống thật, thêm tượng Bác Hồ (CHỜ THẦY XEM)
- Theo lời thầy: mọi mô phỏng 3D phải giống thật, không hoạt hình. Tải 8 bộ ảnh bề mặt CC0 của Poly Haven (gạch, đá, vữa, ngói, sân lát, cỏ; 84 MB) vào `assets/models/nguon/_vat-lieu/`, nguồn ghi ở `NGUON-CC0.txt`.
- Thư viện mới `tools/blender/vat_lieu_that.py`: vật liệu PBR từ ảnh thật, sau đó nướng (bake) màu, bóng che khuất (AO), pháp tuyến và độ nhám vào một ảnh 2048 để chạy nhẹ trên Pi.
- Dựng lại bằng vật liệu thật: `thap-pho-minh.glb` (6.900 tam giác, 0,79 MB) và `doan-mon.glb` (khoảng 3.000 tam giác, 0,81 MB). File `.blend` cùng thư mục vẫn là bản cũ; khi cần, chạy lại script để có bản mới.
- `js/scene.js`: đổi ánh sáng sang ACES, dùng môi trường bầu trời tự sinh (không tải HDRI), chỉnh lại đèn. TRAN-NV01 vẫn hiển thị bình thường.
- Tượng Bác Hồ: bản quét của Mr. Mushi trên Sketchfab, **CC BY-NC-SA 4.0, chỉ dùng minh họa**. File gốc `assets/models/nguon/tuong-bac-ho-goc.glb`, bản nén `tuong-bac-ho-nen.glb` (43.194 tam giác, 0,67 MB). Ghi công trong `NGUON.md`. Bia ghi tiếng Anh, GV Sử cần xác nhận địa điểm.
- Còn dở: sa bàn Bạch Đằng vẫn là kiểu cũ, cần làm lại theo hướng giống thật. Đại tướng Võ Nguyên Giáp chưa làm. Đã kiểm tra trên trình duyệt (holo và điện thoại, không lỗi); chưa thử trên thiết bị thật.

### Cập nhật 13/12/2026 – Claude: Tháp Phổ Minh (dựng lại) và Đoan Môn – Hoàng thành Thăng Long (CHỜ THẦY XEM, CHỜ GV SỬ DUYỆT)
- Tra nguồn và ảnh thật trước khi dựng. Tháp Phổ Minh bản 1 sai màu (gạch đỏ – thực tế xám sẫm phong hóa) và sai tỉ lệ; bản 2: cao đúng 19,51 m, tầng 1 đá có trụ góc + 13 tầng gạch, bệ 2 lớp cánh sen, đỉnh bút lông (đỉnh hiện nay), sân trũng 8,6 m có lan can. 2.292 tam giác, 0,14 MB. Bảng dữ kiện: `docs/tai-nguyen/thap-pho-minh-su-lieu.md`. Bản 1 lưu ở `assets/models/nguon/_blender/thap_pho_minh_ban1.py`.
- Đoan Môn (`tools/blender/doan_mon.py`): dài 46,5 m chữ U, 5 cửa vòm, lầu 2 tầng 8 mái. LƯU Ý: Hoàng thành không còn công trình thời Trần trên mặt đất; mô hình là dáng hiện nay (Lê sơ, tu bổ thời Nguyễn) tại đúng vị trí cổng Lý – Trần. 1.268 tam giác, 0,07 MB. Bảng dữ kiện: `docs/tai-nguyen/doan-mon-su-lieu.md`.
- Cả hai chưa gắn thẻ; xem thử qua file tạm `data/_xem-sa-ban.json` (XEM-DT01, XEM-DD01). Chưa thử trên thiết bị thật.
- Cài 11 skill Blender (MIT, github.com/arjun988/blender-skills) vào `~/.claude/skills/` theo yêu cầu thầy (không cài phần MCP của repo).

### Cập nhật 13/12/2026 – Claude: làm đẹp mô hình xoay sa bàn Bạch Đằng (CHỜ THẦY XEM)
- Thầy chê mô hình xoay còn xấu; video 36 giây tạm hoãn (đã dừng render, file `assets/video/sa-ban-bach-dang.mp4` vẫn là bản cũ có lỗi thuyền trên cạn – chưa dùng).
- Bản nhẹ: sa bàn bo tròn (siêu elip) có vách cắt lớp đất và đế gỗ sẫm; khung cắt mở lên phía Bắc để giữ núi đá Tràng Kênh; núi đá vôi dựng dạng tháp, đỉnh phủ cây; dải rừng sú vẹt dọc hai bờ; cây tán tròn 3 sắc xanh mọc thành mảng; màu tươi hơn; thuyền, cờ, bè lửa phóng to 1,5 lần; cọc to hơn. 43.488 tam giác, 0,72 MB.
- Góc nhìn hologram đề xuất: `holo_elev` 0.5, `holo_scale` 1.8 (1.9 trở lên bị cắt ở đường chéo). Chưa thử trên thiết bị thật.

### Cập nhật 13/12/2026 – Claude: sửa lỗi thuyền đi trên cạn ở sa bàn Bạch Đằng
- Lỗi do thầy phát hiện: đường tim sông vẽ tay cắt qua đất ở nhiều đoạn, đội hình thuyền rộng hơn lòng sông, khóa chuyển động thưa nên thuyền cắt góc qua bờ.
- Sửa trong `tools/blender/sa_ban_bach_dang.py`: máy tự dò đường thủy trên mặt nạ nước OSM (A*, ưu tiên giữa dòng) cho sông chính, sông Giá, đường thuyền Nguyên tản vào bãi cọc và đường bè lửa; giới hạn độ lệch đội hình trong lòng sông; khóa dày hơn; thêm bước tự sửa (chèn khóa kéo về nước) và tự kiểm tra mọi thuyền mỗi 2 khung. Kết quả: 0 lần nằm trên cạn ở cả bản video lẫn bản nhẹ.
- Đã xuất lại mô hình nhẹ (37.200 tam giác, 0,56 MB); đang render lại video. Chưa thử trên thiết bị thật.

### Cập nhật 13/12/2026 – Claude: sa bàn Bạch Đằng bản 2 theo hướng C (video + mô hình xoay) – CHỜ THẦY VÀ GV SỬ DUYỆT
- Thầy duyệt hướng C. Căn cứ: bảng dữ kiện có trích nguồn `docs/tai-nguyen/sa-ban-bach-dang-su-lieu.md` + sơ đồ bố cục `docs/tai-nguyen/sa-ban-bach-dang-bo-cuc.png` (nền sông OpenStreetMap ODbL, bản đồ trận đánh Lưu Ly CC BY 3.0). GV Sử cần ghi ý kiến vào cột cuối bảng.
- Địa hình thật: `tools/blender/lay_dia_hinh_bach_dang.py` trích dòng sông, núi, bãi cọc từ OSM (dữ liệu gốc ở `assets/models/nguon/_osm/`, không lên git) → `tools/blender/du-lieu/bach-dang-nuoc.png`, `bach-dang-moc.json`.
- `tools/blender/sa_ban_bach_dang.py` viết lại (bản 1 lưu ở `assets/models/nguon/_blender/sa_ban_bach_dang_ban1.py`): 3 bãi cọc đúng vị trí khảo cổ (Má Ngựa ước lượng), cọc nghiêng 30–45° phủ cỏ, núi đá vôi Tràng Kênh theo độ cao thật (phóng đại), 72 thuyền Nguyên, 5 cánh quân Đại Việt, bè lửa, thuyền bị bắt cắm cờ đỏ, phụ đề từng pha. Ba chế độ: `video` (36 giây, 720×720, nền đen), `anh` (ảnh duyệt), `nhe` (mô hình xoay được: 37.440 tam giác, 0,58 MB sau nén, chỉ lấy trận địa chính).
- Web App: trường mới `holo_video` (`js/scene.js`): chiếu video trước, hologram 4 ô có lật gương, mỗi ô cắt theo tam giác mặt kim tự tháp (shader) để 4 ô không chồng nhau, phụ đề đặt ở mép trên khung hình; hết video hoặc chạm sân khấu thì sang mô hình. Đã cập nhật `docs/02`, `tools/validate_pack.py`. Thử bằng Chrome (Playwright, kênh chrome): 0 lỗi. Chưa thử trên Pi (Pi 4 giải mã H.264 bằng phần mềm – cần đo).
- Sản phẩm (CHƯA gắn vào thẻ): `assets/video/sa-ban-bach-dang.mp4`, `assets/models/nguon/_blender/sa-ban-bach-dang-nhe.glb`. Khi được duyệt: TRAN-SK01 thêm `holo_video`, `model`, `holo_elev: 0.75`, `holo_scale: 1.6`.

### Cập nhật 13/12/2026 – Claude: đối chiếu sử liệu sa bàn Bạch Đằng – ĐỀ XUẤT làm lại (CHỜ THẦY DUYỆT)
- Thầy nhận xét bản đầu đơn điệu, dễ sai sử. Đã đối chiếu 4 nguồn (Wikipedia, Bảo tàng Lịch sử Quốc gia, BQL Vịnh Hạ Long, Znews). Sai lệch chính của bản đầu: bãi cọc đặt ngang dòng chính (3 bãi khảo cổ Yên Giang, Vạn Muối, Má Ngựa nằm ở cửa sông Chanh, Rút, Kênh); cọc gần như thẳng (thực tế nghiêng 30–45°, cách nhau ~1 m, gỗ lim/táu dài 1,5–3 m); chỉ 9 thuyền Nguyên (thực tế 400+ thuyền bị bắt); lửa tự bốc (nguồn ghi thuyền chở cỏ khô, củi trôi theo dòng); thiếu vị trí các cánh quân (Trần Hưng Đạo ở Điền Công, hai vua từ Hiệp Sơn, Nguyễn Khoái phía dưới sông, bộ binh Tràng Kênh, đảo Hà Nam); địa hình đồi tròn chung chung.
- Bản đầu giữ lại để tham khảo, KHÔNG dùng. Đề xuất bản mới (3 hướng: mô hình xoay được, video dựng sẵn, hoặc kết hợp) đã gửi thầy trong phiên chat; chờ thầy chọn + GV Sử duyệt bố cục trước khi dựng.

### Cập nhật 13/12/2026 – Claude: sa bàn trận Bạch Đằng 1288 có chuyển động (CHỜ THẦY/GV SỬ DUYỆT)
- Thầy Bằng yêu cầu dựng sa bàn chi tiết, có chuyển động các mũi tiến công. Script `tools/blender/sa_ban_bach_dang.py` (tự dựng bằng code, không dùng mô hình người khác): khung gỗ, địa hình hai bờ có núi đá và rừng, 3 bãi cọc đầu bịt sắt, 9 thuyền chiến Nguyên, 13 thuyền nhẹ Đại Việt, 16 cờ phục binh. Chuyển động 20 giây lặp lại: nhử địch lúc triều lên → triều rút, lộ bãi cọc, thuyền Nguyên mắc cọc → cờ phục binh dựng lên, 4 mũi tiến công đỏ (hai bờ, thượng nguồn, cửa biển) → thuyền Nguyên cháy, 3 chiếc chìm. Sau nén: 19.910 tam giác, 0,35 MB (đạt ngưỡng).
- File: `assets/models/nguon/_blender/sa-ban-bach-dang.glb` (+ `.blend`, ảnh xem trước trong `anh-sa-ban-bach-dang/`). CHƯA gắn vào thẻ nào, chưa thay mô hình của TRAN-SK01: chờ thầy quyết. Nếu gắn: thêm `"holo_elev": 0.75, "holo_scale": 1.6`, `trust: "minh_hoa"`.
- Web App (`js/scene.js`): phát chuyển động có sẵn trong `.glb` (AnimationMixer, lặp mãi); trường tùy chọn mới `holo_elev` (camera nhìn chếch xuống cho sa bàn). Thẻ không khai báo giữ nguyên góc nhìn cũ (đã chạy lại TRAN-NV01, TRAN-SK01: 0 lỗi). Đã cập nhật `docs/02` và `tools/validate_pack.py`.
- Địa hình, vị trí bãi cọc, số thuyền là ƯỚC LƯỢNG để kể diễn biến: GV Sử cần duyệt. Chưa đo FPS trên Pi (chưa thử trên thiết bị thật): sa bàn có 100 đoạn chuyển động, cần đo khi có Pi.
- Blender MCP: đã cài add-on (localhost:9876) và khai báo máy chủ `blender` trong cấu hình Claude Code cấp người dùng; cần khởi động lại phiên Claude Code + Blender mới dùng được.

### Cập nhật 13/12/2026 – Claude: dựng mô hình bằng Blender (thử Tháp Phổ Minh)
- Thầy chê nguồn 3D chưa đủ ấn tượng. Tìm thêm trên Sketchfab (xếp theo lượt thích) và Smithsonian: không có mô hình thời Trần nổi bật hơn; mô hình ấn tượng nhất là rồng đồng Huế (thời Nguyễn) – không hợp gói Trần.
- Thầy cài Blender 5.3.1 (`F:/Blender/blender.exe`). Claude viết `tools/blender/thap_pho_minh.py` (dựng bằng code, chú thích tiếng Việt): 14 tầng, cao ~20,8 m, ~6.400 tam giác, gạch/đá vẽ bằng code. Chạy: `blender -b -P tools/blender/thap_pho_minh.py -- <ra.glb> [anh.png] [file.blend]`. File `.blend` để mở bằng giao diện: `assets/models/nguon/_blender/thap-pho-minh.blend` (không lên git). Xem thử trong Web App bằng dữ liệu tạm: holo + điện thoại hiện đúng, 0 lỗi. CHƯA gắn vào thẻ nào; kích thước tầng là ước lượng, cần GV Sử xem.

### Cập nhật 13/12/2026 – Claude: đề xuất 9 thẻ + nguồn 3D (CHỜ THẦY/GV SỬ DUYỆT)
- Đề xuất (chưa tạo thẻ, chưa viết nội dung): Bộ ba 1 Bạch Đằng (NV01 Trần Hưng Đạo ✓3D, SK01 Bạch Đằng ✓3D, DT01 Đền Kiếp Bạc – không có 3D); Bộ ba 2 Hào khí Đông A (SK02 Sát Thát – ảnh 2D, TP01 Hịch tướng sĩ – cuộn giấy Kigha CC BY, NV02 Trần Quốc Toản hoặc SK Hội nghị Diên Hồng – không có 3D); Bộ ba 3 Văn hóa thời Trần (DT02 ấm gốm men ngọc TK13–14 artsmia CC0 bản quét bảo tàng, DT03 thạp gốm hoa nâu minhduc29062k3 CC BY, DD01 Hoàng thành Thăng Long – Lá đề vudn54 CC BY hoặc Gạch thời Trần atlantictruong19 CC BY).
- Không tải được (chỉ xem): tháp gốm hoa nâu, đôi rồng đá chùa Phổ Minh. Không tìm thấy mô hình: Đền Kiếp Bạc, Tháp Phổ Minh, Trần Nhân Tông, Trần Quốc Toản, thuyền chiến thời Trần.

### Cập nhật 13/12/2026 00:05 – Claude: mô hình Trần Hưng Đạo + sắp xếp thư mục
- **TRAN-NV01 có mô hình 3D:** thầy Bằng tải "Trần Hưng Đạo" (WaitingPony750, Sketchfab, CC BY 4.0) → `assets/models/nguon/tran-hung-dao-goc.glb` (80 MB, 1,5 triệu tam giác). `tools/optimize-model.sh` → `assets/models/TRAN-NV01.glb` (43.198 tam giác, 0,68 MB). `data/tran.json`: điền `model`, `credit` (không đụng nội dung lịch sử). `validate_pack.py` OK. Chụp bằng Playwright ở chế độ holo và điện thoại: hiện đúng, 0 lỗi; ảnh kiểm tra `assets/models/nguon/_kiem-tra-holo-TRAN-NV01.png`. Cỡ bằng cột cọc Bạch Đằng (Web App tự co về chuẩn); độ sáng và `holo_scale` để T10 chỉnh trên mica thật. Chưa đo FPS trên Pi. Mô hình là minh họa, trang phục cần GV Lịch sử xem.
- Sửa: thư mục tải về `nguon/tran-hung-ao/` không bị `.gitignore` chặn → đổi thành `nguon/tran-hung-dao-goc.glb` + `nguon/_anh-be-mat-tran-hung-dao/` (đều bị chặn đúng quy ước).
- **Sắp xếp thư mục `BUILD/HistoBox/`** (chỉ di chuyển, không xóa): thiết kế gốc → `thiet-ke/` (phôi NTAG215, 6 nhãn, `anh-mau-goc/`, `kho-cu-69x94mm/`), các .zip → `file-nen-goc/`, bản chụp ngày 11 → `luu-tru/`. 2 phôi 69×94 mm không còn dùng trong kho (`assets/img/card-kit/*-69x94mm.png`) → `luu-tru/phoi-69x94mm-tung-dung-trong-du-an/`. Sơ đồ: `BUILD/HistoBox/DOC-TRUOC-cau-truc-thu-muc.md`. Các đường dẫn cũ ghi trong nhật ký phía dưới là vị trí trước ngày 13/12.
- Thầy Bằng đồng ý, đã xóa (13/12): 2 file `debug.log` (kho code và thư mục ngoài, log Chromium) và `docs/video/_kiem-tra/` (9 MB ảnh kiểm tra video).

### Cập nhật 12/12/2026 23:30 – Claude: sửa lỗi bộ sinh QR
- `vendor/qrcode/qrcode-gen.js`: đoạn giữ chỗ thông tin định dạng ghi đè 2 ô vạch thời gian (6, 8) và (8, 6) thành trắng (chuẩn phải đen). Đã bỏ qua ô số 6. Kiểm bằng bộ giải mã QR độc lập viết theo chuẩn (Python, để ở thư mục tạm): 33 mã thử, phiên bản 1–9, đủ 4 mức L/M/Q/H, link dài và chữ tiếng Việt: trước khi sửa đọc đúng nội dung nhưng sai vạch thời gian, sau khi sửa đúng hết. Đã xuất lại `assets/img/cards/TRAN-SK02.png`, `VL-NV01.png` (+ ảnh nhúng `satThatCard`); đọc QR thẳng từ điểm ảnh thẻ xuất ra: đúng link, không lỗi. Chưa quét bằng điện thoại thật.
- Thầy hỏi cách tự chỉnh QR để in mà không dùng web có quảng cáo: Claude đề xuất ô "Link QR riêng" hoặc trang `tools/tao-qr.html`. **Thầy chốt giữ nguyên:** QR trên thẻ trỏ về Web App (`<URL gốc>?id=<mã thẻ>`), không thêm tính năng.

### Cập nhật 12/12/2026 23:10 – Claude: bộ 6 nhãn phân loại của thầy Bằng
- Nguồn `BUILD/HistoBox/HistoBox_Bo6NhanPhanLoai_TrongSuot_300DPI/` (6 ảnh 680 × 620, nền trong suốt) → `assets/img/card-kit/nhan/nhan-*.png`, nhúng vào `tools/card-kit-assets.js` (khóa `nhanSuKien`…`nhanTacPham`). Thay icon Sự kiện lẻ (đã xóa `icon-su-kien.png`, khóa `iconSuKien`).
- Công cụ thẻ có 6 loại: `SK` Sự kiện · `NV` Nhân vật · `DD` Địa danh · `DT` Di sản (giữ mã cũ của di tích để không phải đổi mã thẻ đã có) · `TD` Triều đại · `TP` Tác phẩm. Cả 6 nhãn co cùng tỉ lệ × 0,1367, đặt ở 99, 94; nhãn Sự kiện trùng chỗ icon trong mẫu 04.
- **Đổi cấu trúc gói thẻ (mục 3.5 AGENTS):** `tools/validate_pack.py` nhận thêm `DD`, `TD`, `TP`; `js/app.js` hiện tên 6 loại (DT hiện "Di sản"); đã cập nhật `docs/02`, `README.md`, `tools/README.md`, `.agent/workflows/them-the.md`. Chạy kiểm tra `data/tran.json`, `data/demo-satthat.json`: OK; thử mã `TP` hợp lệ, mã `XX` bị báo lỗi đúng. Xuất lại `assets/img/cards/*`. Chưa in thử.
- Thầy Bằng chốt (12/12): thẻ di tích mã `DT` mang nhãn **Di sản**.

### Cập nhật 12/12/2026 22:50 – Claude: thay phôi chuẩn NTAG215 của thầy Bằng
- Nguồn: `BUILD/HistoBox/HistoBox_NTAG215_PhoiChuan_300DPI/` (686 × 1059 px). Chép vào `assets/img/card-kit/`: phôi 01 → `front-frame-ntag215-58x89.6mm.png` (trùng từng điểm ảnh với khung cũ, ô tranh vẫn 129, 304 → 556, 627 nên giữ tọa độ `L`), phôi 03 → `back-ntag215-58x89.6mm.png`, icon → `icon-su-kien.png`. Đã nhúng lại vào `tools/card-kit-assets.js` (khóa mới `backCardNTAG`, `iconSuKien`; bỏ `backCardGoc`).
- Mặt sau vẽ thẳng phôi 03 1:1, hết lề đỏ dư. Mặt trước so với mẫu 04 (Sát Thát): thẻ Sự kiện dùng icon thầy vẽ; chữ mô tả nghiêng 18,5 px căn giữa dọc; QR 132 px (11,2 mm) ở 111, 784; mã thẻ 19 px màu #7c2c1f. Đã xuất lại `assets/img/cards/*` và 2 ảnh nhúng. Chạy Playwright: 0 lỗi. Chưa in thử, chưa quét QR bằng điện thoại.
- Mẫu 04 ghi mã "T-001", công cụ vẫn in `card_id` (vd TRAN-SK02) vì Web App dùng mã này. Thầy muốn kiểu mã ngắn thì báo.

### Việc dở – thầy Bằng sửa tiếp ngày 13/12/2026 (ghi 12/12/2026, Claude)
**Trạng thái công cụ thẻ hiện tại** (`tools/card-studio.html`, chưa commit, nhánh `viec/the-va-mo-phong-cam-the`):
- Mặt trước: phôi `assets/img/card-kit/front-frame-ntag215-58x89.6mm.png` tách từ ô giữa `filemau.png`; tọa độ chữ theo ô trái `filemau.png` (hằng `L`). Đã so chồng, khớp. Tranh mẫu cắt lệch phải để hiện đủ dấu đỏ.
- Mặt sau: dùng NGUYÊN `matsau.png` (= `assets/img/card-kit/back-69x94mm.png`), co đều × 0,843, lề đỏ dư trên/dưới khoảng 5 mm. Biểu tượng NFC mặc định tắt.
- File in: decal 53 × 84,6 mm (cắt), tràn lề 1,5 mm = 662 × 1035 px, là phần giữa của bản thiết kế 686 × 1059 px (thẻ 54 × 85,6 + tràn lề 2 mm). A4 3 × 3, 2 tờ riêng trước/sau.
- Phông Noto Serif (SIL OFL) đã có trong `vendor/fonts/`.

**Thầy Bằng sẽ sửa:**
- [ ] Thiết kế mặt trước / mặt sau (file gốc ở `BUILD/HistoBox/`: `filemau.png`, `mattruoc.png`, `matsau.png`).
- [x] (Đã xong 12/12 22:50 bằng phôi chuẩn) Nếu muốn mặt sau hết lề đỏ dư: vẽ mặt sau đúng khổ **686 × 1059 px** (58 × 89,6 mm, 300 DPI). Mặt trước nếu đổi phôi khung cũng giữ khổ này và ô tranh trong suốt; báo Claude để thay file và chỉnh tọa độ `L`.

**Còn phải làm sau khi thầy chốt thiết kế:**
- [ ] Xuất lại `assets/img/cards/*` + 2 ảnh nhúng trong `tools/card-kit-assets.js` (Claude làm, khoảng 5 phút).
- [ ] In thử 1 tờ A4 giấy thường ở Actual size: đo đường cắt 53 × 84,6 mm, đặt lên phôi PVC.
- [ ] Quét QR (12 mm) bằng điện thoại; bật GitHub Pages trước để địa chỉ `https://bancf.github.io/HistoBox/?id=...` mở được.
- [ ] Xem chữ mô tả (khoảng 4,6 pt với 130 ký tự) in ra có đọc được không; nếu nhỏ thì học sinh viết ngắn lại.
- [ ] Quyết định commit nhánh `viec/the-va-mo-phong-cam-the` (video 15 MB có đưa lên git không, xóa `docs/video/_kiem-tra/` và `debug.log` không).

### Tổng kết trạng thái đến 11/12/2026
**Đã xong và đã gộp vào `main` (chưa push lên GitHub):** T02 kiểm tra gói thẻ · T05 canh giờ phụ đề · T07 số liệu + `tools/stats.html` · T11 phông chữ không mạng · T04 tối ưu mô hình 3D + Cọc Bạch Đằng cho `TRAN-SK01` (còn đo FPS trên Pi).

**Đang dở – cần hoàn thành (theo thứ tự ưu tiên):**
1. ✅ *(11/12, 23h: đã chốt `https://bancf.github.io/HistoBox/`, kho `github.com/BANCF/HistoBox` công khai, đã push `main`; đã sửa địa chỉ mặc định trong `tools/card-studio.html`, `README.md`, `docs/02`. Còn: bật GitHub Pages; xuất lại ảnh thẻ cũ trong `assets/img/cards/` vì QR cũ trỏ `pascal-edu.github.io`.)* **Chốt địa chỉ GitHub Pages TRƯỚC KHI IN THẺ** (tên tài khoản/kho, ví dụ `https://<tên>.github.io/<kho>/?id=...`). Mã QR in trên thẻ chứa địa chỉ này; in rồi mới đổi là phải in lại. Cần thầy Bằng quyết. Liên quan T08.
2. **Duyệt nhánh `viec/the-va-mo-phong-cam-the`** (công cụ in thẻ, QR, mô phỏng Sát Thát của Antigravity + docs/07 + video của Claude): thầy chạy thử → Claude commit, gộp `main`. Trước khi commit cần quyết: có đưa video 15 MB lên git không; xóa `docs/video/_kiem-tra/` và `debug.log` (file rác của Chromium).
3. **Push `main` lên GitHub**: thầy đã dặn đợi chạy thử xong.
4. **T03 khung 9 thẻ**: chờ thầy gửi danh sách 9 thẻ và 3 bộ ba → rồi dùng `tools/card-studio.html` xuất A4 in thử.
5. **Khi linh kiện về – T01, T06**: lắp theo `docs/07`, ghi kết quả nghiệm thu; đo FPS hologram trên Pi (khép T04). Đề xuất: viết trước `pi/test_hw.py` (thử đèn, còi, nút, đọc thẻ, đo thời gian báo rút) để linh kiện về là chạy được ngay.
6. **Ghi/khóa chip NFC**: chỉ làm sau mục 1; khóa rồi không sửa được.
7. **T10 tinh chỉnh hologram**: cọc Bạch Đằng mảnh và tối trên mica; Antigravity đề xuất `"holo_scale": 1.25` cho `TRAN-SK01`.
8. **Việc của HS/GV**: lời thuyết minh, câu hỏi, nguồn cho 9 thẻ (GV Lịch sử duyệt 14/12 và 18/12); quyết `trust` của `TRAN-SK01` (`minh_hoa` hay `phuc_dung`).
9. **Còn treo, chờ thầy quyết (ngoài backlog)**: (a) đầu đọc NFC USB kiểu bàn phím 13,56 MHz làm phương án dự phòng khi chưa có Pi; (b) thời gian trả lời bị tính dài thêm khoảng 4 giây khi thông báo "Bộ ba" che câu hỏi.

**Mốc:** đăng ký tên dự án 18/12 · đóng băng tính năng tối 20/12 · thử nghiệm lớp 7 21–22/12 · nộp hồ sơ 16h00 25/12.
- Nhận xét của thầy Bằng:


---

## 14/12/2026 · Giao diện Web · Trang chủ dự án & nâng cấp giao diện 3 chế độ · Antigravity
- Trạng thái: Đã duyệt giao diện (chờ gộp vào `main`)
- Đã làm:
  1. **Nâng cấp giao diện 3 chế độ Web App (`index.html`, `css/app.css`, `js/app.js`, `js/scene.js`):** đồng bộ nhận diện với bộ thẻ vật lý HistoBox (chạy 100% không mạng với `Be Vietnam Pro` và `Noto Serif` trong `vendor/fonts/`):
     - **Màn chiếu (`?mode=screen`):** nền Sơn mài tối ấm (`#110c0b` / `#191210`), kẻ chỉ đồng cổ (`#d4af6a`), nhấn đỏ son (`#8f1d18`), hiển thị bộ 6 nhãn phân loại đồng cổ (`assets/img/card-kit/nhan/nhan-*.png`), màn chờ có mặt sau thẻ thật `back.png`, điểm nhấn chỉ mục bảo tàng, vạch tiến độ phụ đề và ấn thưởng Bộ ba lịch sử.
     - **Điện thoại (`?id=...`):** giữ tủ kính 3D nền sơn mài phía trên và trang **Sử ký Giấy Dó ấm (`#f3ecdc`)** chữ mực tàu (`#1f1814`) phía dưới.
     - **Hologram (`?mode=holo`):** giữ nguyên nền đen tuyệt đối `#000000` cho kim tự tháp mica.
     - Giữ nguyên toàn bộ 49 ID DOM gốc, giao thức WebSocket, bảng giả lập ghi CSV và toàn bộ phím tắt.
  2. **Dựng Trang chủ dự án HistoBox tại địa chỉ gốc `/` (`css/home.css`, `js/home.js`):**
     - Chỉ nạp động `js/home.js` khi ở `mode=home` để Pi kiosk (`?mode=screen&autostart=1`, `?mode=holo`) không tốn thêm tài nguyên.
     - Hero điện ảnh với **mặt Trống đồng Đông Sơn (kiểu Ngọc Lũ)** vẽ bằng SVG thuần (mặt trời 14 tia, vành răng lược, 24 vòng tròn tiếp tuyến, 16 Chim Lạc bay ngược chiều kim đồng hồ) xoay êm phía sau **quạt 3 thẻ thật nghiêng 3D theo chuột** (`VL-NV01.png`, `TRAN-SK02.png`, `back.png`) và luồng chiếu hologram thư pháp `殺韃` (`sat-that-holo.png`).
     - **Đàn 6 Chim Lạc Đông Sơn** bay nhẹ quanh trang theo nhiều tầng độ sâu (có parallax khi cuộn, không cản thao tác bấm, tự ẩn khi `prefers-reduced-motion`).
     - Đủ 6 chương: Dải chữ chạy ngang (Marquee), 4 nhịp chạm lịch sử, chương Giấy Dó trưng bày 6 nhãn phân loại + 3 thẻ lật 3D, **Phòng trưng bày 3D trực tiếp** (nạp lười Three.js khi cuộn tới: Trần Hưng Đạo, Cọc Bạch Đằng, Hologram Sát Thát), cổng chọn 4 chế độ + bộ công cụ và phần giới thiệu dự án SV_STARTUP IX của Trường Tiểu học – THCS Pascal.
  3. Cập nhật `README.md`, `AI-LOG.md` và `HANDOFF-LOG.md`.
- File đã sửa: `index.html`, `css/app.css`, `css/home.css` (mới), `js/app.js`, `js/home.js` (mới), `js/scene.js`, `README.md`, `AI-LOG.md`, `HANDOFF-LOG.md`.
- Cách kiểm tra (thầy Bằng làm theo):
  1. Chạy `python -m http.server 8000` ở gốc kho (hoặc mở cổng `8090` đang chạy sẵn).
  2. Mở `/` để xem Trang chủ dự án (trống đồng xoay, chim Lạc bay, bấm quạt thẻ Hero, lật 3 thẻ Giấy Dó, xoay mô hình 3D trực tiếp).
  3. Mở `/?mode=screen&ws=off` (Màn chiếu Sơn mài), `/?id=TRAN-NV01` (Điện thoại Giấy Dó) và `/?mode=holo&ws=off&id=TRAN-NV01` (Hologram nền đen tuyệt đối).
- Đã thử: `node --check` cho `js/app.js`, `js/home.js`, `js/scene.js` đạt 0 lỗi; `python tools/validate_pack.py data/tran.json` và `data/demo-satthat.json` báo `OK`; 0 đường dẫn mạng ngoài (`https?://`); giữ đủ 49/49 ID DOM gốc; kiểm tra HTTP `200` trên tất cả tài nguyên cục bộ.
- Chưa thử trên thiết bị thật: chưa thử trên Raspberry Pi 4 (kiosk 2 màn hình, RC522, GPIO), kim tự tháp mica thật và điện thoại thật.
- Giải thích cho học sinh (3–5 câu, để HS4 hiểu và trình bày): Khi người dùng mở thẳng trang chủ, `js/app.js` nhận diện không có tham số `?mode=` hay `?id=` nên kích hoạt chế độ Trang chủ (`mode=home`) và nạp riêng tệp `js/home.js`; ngược lại, khi Pi hoặc điện thoại quét QR mở kèm `?mode=` hoặc `?id=`, trang chủ bị ẩn và `js/home.js` không được tải nên máy vẫn nhẹ. Cùng một khung HTML nhưng nhờ biến màu CSS (`:root` và `body[data-mode="phone"]`), màn chiếu dùng tông Sơn mài tối để nổi khối 3D ở lớp học, còn điện thoại chuyển sang tông Giấy Dó ấm như trang sách sử. Mặt trống đồng Ngọc Lũ và đàn chim Lạc được vẽ hoàn toàn bằng SVG toán học và hoạt ảnh CSS/JavaScript thuần nên chạy mượt mà không cần Internet.
- Việc tiếp theo / cần ai làm gì: Gộp nhánh `viec/giao-dien-web-v0` vào `main` và đẩy lên GitHub để xuất bản lên `https://bancf.github.io/HistoBox/`.
- Nhận xét của thầy Bằng: Đã duyệt giao diện và chốt bản hoàn thiện ngày 14/12/2026.

### Cập nhật 14/12/2026 · Thay Trống đồng & Chim Lạc thật từ mô hình Ngọc Lũ (CC BY 4.0) · Antigravity
- **Đã làm:** Tách trực tiếp 2 ảnh nền trong suốt ánh đồng cổ từ kết cấu gốc của mô hình Trống đồng Đông Sơn (`assets/models/nguon/trong-dong-dong-son-goc.glb`, tác giả `ndnguyen3d`, Sketchfab, CC BY 4.0): `assets/img/art/trong-dong-dong-son.png` (900×900 px, đầy đủ mặt trời 14 tia, người đội mũ lông chim, nhà sàn, thuyền, hươu và vành Chim Lạc Ngọc Lũ) và `assets/img/art/chim-lac.png` (384×246 px, cận cảnh Chim Lạc khắc trên mặt trống). Cập nhật `js/home.js`, `css/home.css` và ghi công `ndnguyen3d` (CC BY 4.0) ở chân trang `index.html`.
- **Kiểm tra:** Kiểm tra trực quan 2 file PNG tách nền sạch, không lem nền/viền; `node --check` (`js/home.js`, `js/app.js`) đạt 0 lỗi; `validate_pack.py` báo `OK`; HTTP `200` trên tất cả đường dẫn cục bộ; 0 đường dẫn mạng ngoài; 49/49 ID DOM gốc được giữ nguyên.
- **Chưa thử trên thiết bị thật:** Chưa thử trên Raspberry Pi 4 và điện thoại thật.

### Cập nhật 14/12/2026 (lần 2) · Tạo mới Chim Lạc sải cánh Đông Sơn bản gốc · Antigravity
- **Đã làm:** Dùng `image-generator` (Nano Banana) sáng tác mới hoàn toàn hình **Chim Lạc sải cánh Đông Sơn** (`assets/img/art/chim-lac.png`, `480×306` px, nền trong suốt ánh đồng cổ khớp tông với `trong-dong-dong-son.png`): dáng bay vươn thẳng thanh thoát, cổ vươn tự nhiên, mỏ dài, mào xuôi về sau, cánh xòe đối xứng có hoa văn vòng tròn đồng tâm – răng cưa – lông vũ khắc đồng (không sao chép mê cung hay chữ từ ảnh tham khảo). Điều chỉnh kích thước đàn 6 Chim Lạc trong `js/home.js` (`118–188 px`, kèm `?v=2` để trình duyệt nạp ngay ảnh mới).
- **Kiểm tra:** Kiểm tra trực quan file PNG tách nền sắc nét, không viền tối, không mất nét cánh/mỏ/đuôi; `node --check` (`js/home.js`, `js/app.js`) đạt 0 lỗi; `validate_pack.py` báo `OK`; HTTP `200` trên cổng `8090`; 0 đường dẫn mạng ngoài.
- **Chưa thử trên thiết bị thật:** Chưa thử trên Raspberry Pi 4 và điện thoại thật.

### Cập nhật 14/12/2026 (lần 3) · Dùng mẫu Chim Lạc thầy Bằng chọn (tách nền & làm sáng) · Antigravity
- **Đã làm:** Tách nền trong suốt và nâng tông vàng sáng rực cho đúng mẫu Chim Lạc thầy Bằng gửi (`assets/img/art/chim-lac.png`, `540×198` px). Cập nhật kích thước đàn 6 Chim Lạc (`136–210 px`, `?v=3`) trong `js/home.js` và tăng độ sáng + hào quang vàng nhẹ trong `css/home.css`.
- **Kiểm tra:** Kiểm tra trực quan `chim-lac.png` nét vàng sáng rõ, không còn nền xám/trắng; `node --check` (`js/home.js`, `js/app.js`) đạt 0 lỗi; `validate_pack.py` báo `OK`; HTTP `200` trên cổng `8090`.
- **Chưa thử trên thiết bị thật:** Chưa thử trên Raspberry Pi 4 và điện thoại thật.

### Cập nhật 14/12/2026 (lần 4) · Nhạc nền cục bộ chỉ phát ở Trang chủ · Antigravity
- **Đã làm:** Chuyển mã bản nhạc *Hào khí Việt Nam – Opening Theme Song | Chiến Thần Lạc Hồng (Holy Thắng x Myomouse)* từ YouTube (`y5Q5llsmi-Q`) thành file cục bộ chạy không mạng `assets/audio/bg-home.mp3` (88 giây, 128 kbps, ~1,35 MB, đã cân bằng âm lượng loudnorm). Thêm nút bật/tắt nhạc nền ở góc dưới trái (`#homeMusicBtn`) và bộ điều khiển `initHomeMusic()` trong `js/home.js`: thử tự phát và tăng âm lượng êm (fade-in 0 → 36%) ngay khi mở Trang chủ; nếu trình duyệt chặn tự phát trước thao tác đầu tiên thì mở khóa ngay ở lần bấm/chạm đầu tiên bất kỳ; tự dừng khi ẩn tab hoặc rời Trang chủ. Do `js/home.js` chỉ nạp khi `mode=home`, nhạc hoàn toàn không phát ở `?mode=screen`, `?mode=holo` hay `?id=...`.
- **Lưu ý bản quyền cho hồ sơ dự thi:** Bài *Hào khí Việt Nam (Holy Thắng x Myomouse)* thuộc bản quyền tác giả; phù hợp chạy trình diễn thử nghiệm nội bộ, trước khi nộp công khai hoặc đưa lên GitHub Pages dự thi SV_STARTUP nên xin phép tác giả hoặc thay `assets/audio/bg-home.mp3` bằng bản hòa tấu CC0/CC BY.
- **Kiểm tra:** `node --check` (`js/home.js`, `js/app.js`) đạt 0 lỗi; `validate_pack.py` báo `OK`; HTTP `200` trên `/assets/audio/bg-home.mp3`, `/`, `/js/home.js`, `/css/home.css`; 0 đường dẫn mạng ngoài; 49/49 ID DOM gốc được giữ nguyên.
- **Chưa thử trên thiết bị thật:** Chưa thử trên Raspberry Pi 4 và điện thoại thật.

---

## Tổng kết ngày 14/12/2026 · Danh sách việc cần kiểm tra lần sau

### Đã hoàn thành hôm nay (14/12/2026)
1. Cài skill `web-design-engineer` vào cấu hình toàn cục (`~/.gemini/config/skills/web-design-engineer`, không nằm trong kho git).
2. Nâng cấp giao diện Web App 3 chế độ đồng bộ với bộ thẻ vật lý HistoBox:
   - **Màn chiếu (`?mode=screen`):** Sơn mài tối ấm & Đồng cổ Đông Sơn, phông `Be Vietnam Pro` + `Noto Serif`, đủ 6 nhãn phân loại offline, màn chờ thẻ thật `back.png`, vạch tiến độ phụ đề.
   - **Điện thoại (`?id=...`):** Tủ kính 3D nền sơn mài phía trên + trang **Sử ký Giấy Dó ấm (`#f3ecdc`)** phía dưới.
   - **Hologram (`?mode=holo`):** Giữ nguyên nền đen tuyệt đối `#000000` cho kim tự tháp mica.
3. Xây dựng **Trang chủ dự án HistoBox** tại địa chỉ gốc `/` (nạp động `js/home.js` chỉ khi ở `mode=home` để Pi kiosk không tốn tài nguyên):
   - Hero điện ảnh: quạt 3 thẻ thật nghiêng 3D theo chuột, luồng chiếu hologram thư pháp `殺韃`, **Mặt Trống đồng Ngọc Lũ thật xoay** (`assets/img/art/trong-dong-dong-son.png`, tách từ mô hình của `ndnguyen3d`, CC BY 4.0) và **đàn 6 Chim Lạc ánh vàng bay quanh trang** (`assets/img/art/chim-lac.png`, tách nền & nâng sáng từ mẫu thầy Bằng chọn).
   - Đủ 6 chương: Dải chữ chạy ngang, 4 nhịp tương tác, chương Giấy Dó có 6 nhãn + 3 thẻ lật 3D, **Phòng trưng bày 3D trực tiếp** (nạp lười Three.js: Trần Hưng Đạo, Cọc Bạch Đằng, Hologram Sát Thát), cổng chọn 4 chế độ & bộ công cụ, giới thiệu dự án SV_STARTUP IX của Trường Tiểu học – THCS Pascal.
4. Gắn **nhạc nền cục bộ** `assets/audio/bg-home.mp3` (*Hào khí Việt Nam – Holy Thắng x Myomouse*, 88 giây, 128 kbps, ~1,35 MB, 100% không mạng): tự phát khi mở Trang chủ (mở khóa ngay ở thao tác đầu nếu trình duyệt chặn), nút sóng âm bật/tắt góc dưới trái, **chỉ phát ở Trang chủ**.
5. Gộp nhánh `viec/giao-dien-web-v0` vào `main` và đẩy lên GitHub `BANCF/HistoBox`.

### Cần kiểm tra lại ở phiên sau
- [ ] Mở bản trực tuyến `https://bancf.github.io/HistoBox/` trên máy tính & điện thoại thật để kiểm tra cả 4 địa chỉ: Trang chủ (`/`), Điện thoại (`/?id=TRAN-NV01`), Màn chiếu (`/?mode=screen&ws=off`), Hologram (`/?mode=holo&ws=off&id=TRAN-NV01`).
- [ ] Kiểm tra hành vi tự phát nhạc nền + nút bật/tắt ở góc dưới trái trên điện thoại thật, và xác nhận nhạc tắt hẳn khi chuyển sang Màn chiếu / Điện thoại quét QR.
- [ ] Quyết phương án bản quyền cho nhạc nền `assets/audio/bg-home.mp3` (xin phép tác giả hoặc thay bản hòa tấu CC0 trước hạn nộp hồ sơ 25/12) và xác nhận nguồn bản quyền mẫu `chim-lac.png`.
- [ ] Thử thực tế trên Raspberry Pi 4 (kiosk 2 màn hình, đầu đọc RC522, đo FPS 3D & kiểm tra không lag).

## 14/12/2026 · Trang chủ · Phóng to sân khấu thẻ ở phần đầu · Claude
- Theo góp ý của thầy Bằng: bỏ khối `.h-pyramid-beam` (tam giác, nón sáng, ảnh `sat-that-holo.png`) khỏi `index.html` và CSS tương ứng. File ảnh vẫn giữ trong `assets/img/art/`.
- Hero dùng khung `min(1480px, 100% - 96px)`, hai cột bằng nhau; trống đồng `min(860px, 94vw, 94svh)`; cỡ thẻ là biến `--card: clamp(190px, 15.5vw, 258px)` trên `.h-card-fan` (điện thoại 178 px).
- Khổ thẻ chốt: phôi PVC NTAG215 **54 × 85,6 mm** (CR80); file in 58 × 89,6 mm là đã cộng tràn lề 2 mm mỗi cạnh.
- Đã chụp kiểm bằng Playwright ở 1901×903, 1366×768, 390×844: không lỗi, không tràn ngang. Chưa thử trên Pi.

## 15/12/2026 · Trang chủ · Màu phương án 2 và 2 tab trưng bày mới · Claude
- Màu: mọi màu nền tối trong `css/home.css` (kênh lớn nhất < 60) đổi theo công thức R×1,45+7, G×0,92, B×0,88; chữ tối trên nền sáng giữ nguyên. `--mute` của trang chủ là `#d3c4aa`. Màn chiếu, điện thoại, hologram (`css/app.css`) chưa đổi.
- Trưng bày 3D: tab `XEM-SK01` (sa bàn) và `XEM-SK03` (cánh tay Sát Thát) thay `TRAN-SK01`, `TRAN-SK02`; `js/home.js` đọc thêm `data/_xem-sa-ban.json` thay `data/demo-satthat.json`. **Khi xóa `_xem-sa-ban.json` phải chuyển 2 thẻ này sang gói thật.**
- Thư mục thả thẻ mới cho thầy: `BUILD/HistoBox/thiet-ke/the-moi/` (ngoài kho code, có `DOC-TRUOC.md`).

## 15/12/2026 · Thẻ · QR thật cho 8 thẻ mới, gói thẻ theo chủ đề · Claude
- Ảnh gốc thầy gửi: `BUILD/HistoBox/thiet-ke/the-moi/MatTheMau_0*.png`. Bản đã thay QR, giữ nguyên độ phân giải để in: `thiet-ke/the-moi/da-sua-qr/<card_id>.png` (ngoài kho). Bản web 720 px WebP: `assets/img/cards/<card_id>.webp`.
- QR đặt đúng chỗ QR cũ, cạnh khoảng 10,3–10,4 mm khi thẻ rộng 54 mm (đặc tả cũ 11,2 mm).
- **Lưu ý in:** ảnh thầy gửi tỉ lệ 0,69–0,72 (rộng/cao), thẻ PVC 54 × 85,6 mm là 0,63. In vừa khổ thẻ sẽ phải cắt bớt hai bên hoặc co dọc; cần thầy chỉnh lại khổ ảnh 686 × 1059 px (58 × 89,6 mm có tràn lề) trước khi in. Ba ảnh Sát Thát, lá cờ, Hồ Chí Minh chỉ rộng 930–1016 px (in 54 mm sẽ khoảng 430–470 DPI, vẫn đủ nét).
- Mã thẻ và gói: xem bảng ở `docs/02` mục 4. `data/demo-satthat.json` và `data/_xem-sa-ban.json` vẫn giữ (gói trình diễn, xem thử), không còn được trang chủ dùng cho tab trưng bày.
- Chưa làm: chưa quét QR bằng điện thoại thật; ảnh thẻ ở phần đầu trang chủ (quạt 3 thẻ) vẫn là thẻ cũ; `pi/cards_map.json` chưa có UID của thẻ mới.

### Cập nhật 15/12/2026 – Claude: thẻ đúng phôi chuẩn, hết lệch khổ in
- Thầy gửi tranh minh họa riêng (`thiet-ke/the-moi/Anh-minh-hoa/`, có thêm tranh Trần Hưng Đạo). 9 thẻ (8 thẻ mới + TRAN-NV01) được dựng lại bằng hàm vẽ của `tools/card-studio.html` trên phôi khung NTAG215 chuẩn, nên **đúng khổ in**.
- File in: `thiet-ke/the-moi/the-chuan-ntag215/<card_id>_decal-56x87.6mm.png` (662 × 1035, có tràn lề) và `<card_id>_thanh-pham-53x84.6mm.png` (626 × 999). Thư mục `da-sua-qr/` của lần trước không còn dùng.
- Góc dưới phải thẻ in `card_id` (theo đặc tả docs/02), không còn mã T-003, TL-001… như ảnh thầy gửi.
- Quạt thẻ đầu trang chủ: Hùng Vương (`VL-NV01.png`), mặt sau (`back.png`), Hồ Chí Minh (`HCM-NV01.webp`). Thẻ giữa không còn `scale`/`translateZ`, hai thẻ bên không còn `opacity`, `rotateY`.

## 15/12/2026 · Trang chủ · G1–G5 do Antigravity làm, Claude review · Antigravity + Claude
- Antigravity có token lại; Claude giao G1–G5 trong `.ai/PLAN.md` (model `gemini-4-neon-high`, 4 lượt; lượt G4+G5 hết 9 phút giữa chừng nên chia lại).
- Đã làm: 9 tab Trưng bày 3D (dữ liệu từ 5 gói), khung 3D chỉ phóng to khi giữ Ctrl hoặc sau khi bấm vào khung; Chim Lạc dưới lớp chữ; nút nhạc tròn, ẩn ở chân trang; menu ☰ dưới 1040 px; ảnh WebP cho trang chủ (PNG gốc giữ nguyên, vẫn dùng ở card-studio và dữ liệu thẻ).
- Claude sửa sau review: mô tả tượng Bác; nền tấm menu điện thoại thành màu đặc (backdrop-filter lồng nhau làm trong suốt); `fadeTo()` kẹp âm lượng trong [0, 1] (lỗi có từ trước).
- File `debug.log` ở gốc kho là nhật ký Chromium do agy tạo khi kiểm thử, không đưa vào commit.
- Chưa thử điện thoại thật, Pi.

## 15/12/2026 · Trang chủ · Bố cục đầu trang, Chim Lạc, phông tiêu đề · Antigravity + Claude
- Antigravity: khối chữ đầu trang thẳng mép logo, cột chữ ~47 % / cột thẻ ~53 %; tiêu đề `clamp(38px, 4.45vw, 84px)`; Chim Lạc 7 con (dưới 720 px còn 3), `z-index: 1` dưới chữ và mục Bộ thẻ.
- Claude: phông tiêu đề `.h-title` đổi sang Playfair Display (`vendor/fonts/PlayfairDisplay-*.ttf`, khai báo trong `vendor/fonts/fonts.css`, giấy phép `OFL-PlayfairDisplay.txt`); thiếu phông thì về Noto Serif. Muốn quay lại phông cũ: xóa `"Playfair Display",` ở `.h-title` trong `css/home.css`.
- Chưa thử điện thoại thật, Pi.

## 23/12/2026 · Gói HL: Lê Lợi + sa bàn Chi Lăng (sản phẩm của thầy đồng hành) · Antigravity + Claude
- Mới: `data/hau-le.json` (HL-NV01, HL-SK01), `assets/models/HL-NV01.glb` (từ `nguon/le-thai-to-goc.glb`, Meshopt, 48.477 tam giác, 1,95 MB), `trung-bay/chi-lang/` (+ GHI-CHU.md), ảnh thẻ web + file in trong `thiet-ke/the-moi/the-chuan-ntag215/HL-*`. Trường mới `scene_page` (docs/02, validate_pack).
- QR 8,4 mm (3 px/mô-đun), nhỏ hơn thẻ cũ (11,2 mm) vì giữ nguyên bố cục ảnh của thầy; đã kiểm 0 mô-đun sai, chưa quét bằng điện thoại thật.
- Chưa thử trên Pi 4 (sa bàn ~9 MB, mô hình 150 lưới). Ghi công chờ họ tên thầy đồng hành.
- 23/12 (tối): AI soạn nháp narration/quiz/hotspots/related/sources cho 8 thẻ còn TODO-HS (ngoại lệ quy tắc 2, thầy Bằng yêu cầu trực tiếp). Các gói vẫn `sample: true`, `reviewed_by` rỗng, `note` ghi rõ AI soạn nháp. GV Sử cần duyệt.
