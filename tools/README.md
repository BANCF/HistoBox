# Công cụ phụ HistoBox

Thư mục chứa các công cụ hỗ trợ soạn nội dung và chuẩn bị tài nguyên (thêm theo backlog: T02, T04, T05, T08).

## `validate_pack.py` – Kiểm tra gói thẻ (T02)

Kiểm tra file gói thẻ JSON (ví dụ `data/tran.json`) trước khi chạy thử hoặc nạp lên hộp Pi. Chỉ dùng Python 3 chuẩn, chạy không cần mạng.

### Cách chạy

```bash
# Kiểm tra gói thẻ đầy đủ (báo lỗi nếu còn TODO-HS)
python tools/validate_pack.py data/tran.json

# Kiểm tra khung gói thẻ khi học sinh đang soạn dở (cho phép còn TODO-HS)
python tools/validate_pack.py data/tran.json --allow-todo
```

- Không có lỗi: in `OK` và thoát mã `0`.
- Có lỗi: liệt kê từng lỗi bằng tiếng Việt kèm **số dòng** và **mã thẻ**, thoát mã `1`.

### Các lỗi được kiểm tra
- Sai cú pháp JSON hoặc thiếu trường đầu gói thẻ (`pack`, `title`, `cards`).
- Thiếu hoặc rỗng trường bắt buộc của thẻ: `card_id`, `type`, `title`, `placeholder`, `trust`, `narration`, `quiz`, `sources`.
- `card_id` sai định dạng `^<pack>-(NV|SK|DT)\d{2}$`, bị trùng, hoặc `type` không khớp phần `NV`/`SK`/`DT` trong `card_id`.
- `trust` không thuộc `quet_that`, `phuc_dung`, `minh_hoa`.
- `quiz`: không đủ 3 đáp án A/B/C, đáp án rỗng, hoặc `answer` nằm ngoài `0–2`.
- `hotspots`: chỉ số `at` âm hoặc vượt quá số câu trong `narration`.
- `combos`: trỏ tới mã thẻ không tồn tại trong gói (hoặc lặp thẻ / khác 3 thẻ).
- `audio` / `model`: có khai báo đường dẫn nhưng không tìm thấy file (tính từ thư mục gốc kho).
- Còn đánh dấu `TODO-HS` (trừ khi truyền cờ `--allow-todo`).

## Canh giờ phụ đề (`tools/subtitle-timer.html` – T05)

Công cụ chạy trực tiếp trên trình duyệt **không cần mạng**, không cần cài thêm gì, giúp học sinh tạo mốc thời gian `t` (tính bằng giây, làm tròn 1 chữ số thập phân) cho mảng `narration` trong gói thẻ `data/*.json`.

### Cách dùng nhanh
1. Nháy đúp mở thẳng file `tools/subtitle-timer.html` bằng trình duyệt (Chrome, Edge, Firefox... qua `file://`).
2. **Chọn file thu âm** (`.mp3` hoặc file âm thanh tương đương) từ máy tính.
3. **Dán lời thuyết minh** vào ô văn bản, mỗi câu một dòng (dòng trống sẽ tự bỏ).
4. Bấm **Bắt đầu** rồi nghe giọng đọc; mỗi khi sang câu mới bấm phím **Space** (mặc định câu 1 nhận sẵn `t = 0`, có thể bỏ tích nếu muốn tự bấm cho câu 1). Bấm sai thì nhấn **Backspace** để lùi một câu và bấm lại, hoặc bấm **Làm lại từ đầu**.
5. Sửa lại số giây bằng tay trong bảng nếu cần, kiểm tra thông báo hợp lệ (đủ câu và `t` tăng dần), rồi bấm **Chép JSON** để dán thay trường `"narration"` trong file gói thẻ (`data/*.json`).

## Thống kê số liệu thử nghiệm (`tools/stats.html` – T07)

Mở trực tiếp bằng trình duyệt (`file://`, không cần máy chủ hay mạng). Chọn một hoặc nhiều file CSV do HistoBox xuất ra để lọc theo `ma_buoi` và `nhom`, xem tỉ lệ trả lời đúng theo thẻ / theo đội / theo nhóm, thời gian trả lời trung bình (giây), số lượt trả lời (`su_kien = tra_loi`), và xuất bảng tổng hợp ra file CSV mở được bằng Excel.

Công cụ sẽ thêm theo backlog: `optimize-model.sh` (T04), `qr.html` (T08).
