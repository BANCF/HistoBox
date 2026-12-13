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
- `card_id` sai định dạng `^<pack>-(NV|SK|DT|DD|TD|TP)\d{2}$`, bị trùng, hoặc `type` không khớp phần loại trong `card_id`.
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

## Tối ưu mô hình 3D (`tools/optimize-model.sh` & `tools/optimize-model.ps1` – T04)

Giảm dung lượng và số tam giác của file `.glb` (hoặc `.gltf`) tải về từ Sketchfab hoặc do học sinh tự quét để chạy mượt trên Raspberry Pi 4 và điện thoại. Cần có sẵn Node.js (`node`, `npx`); công cụ gọi `@gltf-transform/cli@4.5.1` theo 6 bước: `dedup` → `weld` → `simplify` (mặc định `<= 45.000` tam giác) → `resize` (ảnh bề mặt `<= 1024 px`, có thể hạ xuống `512` qua tham số thứ 4 nếu file vẫn `>= 2 MB`) → `webp --quality 80` (nén ảnh bề mặt sang WebP) → `meshopt --level high` (nén **Meshopt**, không dùng Draco; Web App giải nén không mạng bằng `vendor/three/addons/libs/meshopt_decoder.module.js`).

### Cách chạy

```bash
# Git Bash trên Windows hoặc bash trên Linux / Raspberry Pi
bash tools/optimize-model.sh <vao.glb> <ra.glb> [so_tam_giac_toi_da] [canh_anh_toi_da]

# Ví dụ tối ưu Cọc Bạch Đằng (mặc định <= 45000 tam giác, ảnh <= 1024 px)
bash tools/optimize-model.sh assets/models/nguon/coc-bach-dang-1288-goc.glb assets/models/TRAN-SK01.glb

# Nếu file ra vẫn >= 2 MB, hạ cạnh ảnh tối đa xuống 512 px (hoặc giảm thêm số tam giác)
bash tools/optimize-model.sh assets/models/nguon/coc-bach-dang-1288-goc.glb assets/models/TRAN-SK01.glb 45000 512
```

Trên Windows PowerShell có bản tương đương:

```powershell
.\tools\optimize-model.ps1 <vao.glb> <ra.glb> [so_tam_giac_toi_da] [canh_anh_toi_da]
```

Sau khi chạy, công cụ in số tam giác và dung lượng trước/sau, đồng thời cảnh báo nếu file ra `>= 2 MB` hoặc `>= 50.000` tam giác.

## Thống kê số liệu thử nghiệm (`tools/stats.html` – T07)

Mở trực tiếp bằng trình duyệt (`file://`, không cần máy chủ hay mạng). Chọn một hoặc nhiều file CSV do HistoBox xuất ra để lọc theo `ma_buoi` và `nhom`, xem tỉ lệ trả lời đúng theo thẻ / theo đội / theo nhóm, thời gian trả lời trung bình (giây), số lượt trả lời (`su_kien = tra_loi`), và xuất bảng tổng hợp ra file CSV mở được bằng Excel.

## Xưởng tạo thẻ, mã QR & dàn trang in A4 (`tools/card-studio.html`)

Mở trực tiếp bằng trình duyệt (`file://`, chạy hoàn toàn không mạng nhờ phôi đóng gói sẵn `tools/card-kit-assets.js` và bộ sinh QR nội bộ `vendor/qrcode/qrcode-gen.js`).

- Đọc trực tiếp file gói thẻ JSON (`data/tran.json`...) hoặc dùng bộ 5 thẻ mẫu sẵn (gồm **Sát Thát `TRAN-SK02`** và **Hùng Vương `VL-NV01`**).
- Tự đổi nhãn phân loại cho 6 loại thẻ (`SK`, `NV`, `DD`, `DT`, `TD`, `TP` – dùng nguyên bộ nhãn thầy Bằng vẽ), đồng bộ mã `card_id` ở góc dưới phải, sinh **mã QR thật** (chuẩn ISO/IEC 18004, mức sửa lỗi M) đặt ở góc dưới trái mặt trước.
- Theo quy chuẩn `docs/02` mục 4b: decal dán thẻ PVC NTAG215 54 × 85,6 mm (dọc). Xuất ảnh từng thẻ **300 DPI** (`56 × 87,6 mm` có tràn lề 1,5 mm để in, hoặc `53 × 84,6 mm` bo góc R2,7 cho Web App `card_image`), tải riêng QR vector `.svg`, và tự **dàn trang decal A4 (3 × 3 = 9 thẻ/trang)** có vạch cắt; mặt trước và mặt sau in trên 2 tờ riêng, chọn *Actual size / 100 %*.

## Mô phỏng cắm thẻ thật & Chiếu Hologram (`tools/demo-cam-the.html`)

Mở trực tiếp bằng trình duyệt (`file://`, không cần mạng hoặc máy chủ). Mô phỏng trọn luồng hộp HistoBox với **thẻ thật Sát Thát (`TRAN-SK02`)**:

- Kéo thả (hoặc bấm nút) để cắm thẻ thật vào khe RC522, lật xem mặt sau trống đồng và soi vị trí chip `NTAG215` nằm sẵn trong thẻ PVC.
- Hiển thị đèn LED RGB, tiếng bíp mô phỏng còi 5 V, 3 nút trả lời vật lý `A/B/C`, màn chiếu lớp học đồng bộ phụ đề & câu hỏi, và hình chiếu chữ **`殺韃` phát sáng** lơ lửng trong kim tự tháp mica.
- Có chế độ **Chiếu 4 mặt thật (Pepper's Ghost)** toàn màn hình nền đen lật gương (`M`) để đặt kim tự tháp mica thật lên màn hình thử nghiệm ngay.
