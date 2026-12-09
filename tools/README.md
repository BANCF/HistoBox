# Công cụ phụ – thêm theo backlog (T02, T04, T05, T08)

## Canh giờ phụ đề (`tools/subtitle-timer.html` – T05)

Công cụ chạy trực tiếp trên trình duyệt **không cần mạng**, không cần cài thêm gì, giúp học sinh tạo mốc thời gian `t` (tính bằng giây, làm tròn 1 chữ số thập phân) cho mảng `narration` trong gói thẻ `data/*.json`.

### Cách dùng nhanh
1. Nháy đúp mở thẳng file `tools/subtitle-timer.html` bằng trình duyệt (Chrome, Edge, Firefox... qua `file://`).
2. **Chọn file thu âm** (`.mp3` hoặc file âm thanh tương đương) từ máy tính.
3. **Dán lời thuyết minh** vào ô văn bản, mỗi câu một dòng (dòng trống sẽ tự bỏ).
4. Bấm **Bắt đầu** rồi nghe giọng đọc; mỗi khi sang câu mới bấm phím **Space** (mặc định câu 1 nhận sẵn `t = 0`, có thể bỏ tích nếu muốn tự bấm cho câu 1). Bấm sai thì nhấn **Backspace** để lùi một câu và bấm lại, hoặc bấm **Làm lại từ đầu**.
5. Sửa lại số giây bằng tay trong bảng nếu cần, kiểm tra thông báo hợp lệ (đủ câu và `t` tăng dần), rồi bấm **Chép JSON** để dán thay trường `"narration"` trong file gói thẻ (`data/*.json`).
