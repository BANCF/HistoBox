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
