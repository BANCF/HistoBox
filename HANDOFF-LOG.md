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
