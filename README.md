# HistoBox v0.1 – bản khung chạy được

> AI agent làm tiếp dự án: đọc `AGENTS.md` trước. Tài liệu thiết kế trong `docs/`.

Cắm thẻ lịch sử vào hộp → mô hình 3D hiện thành hologram trong kim tự tháp mica → loa đọc thuyết minh có phụ đề → câu hỏi → tính điểm, thưởng "Bộ ba lịch sử".
Cùng một Web App chạy ở 4 chế độ (Trang chủ + 3 chế độ tương tác):

| Chế độ | Địa chỉ | Dùng ở đâu |
|---|---|---|
| Trang chủ | `/` | Trang giới thiệu dự án HistoBox (trống đồng xoay, chim Lạc, thẻ lật 3D, phòng trưng bày 3D trực tiếp) |
| Màn chiếu | `/?mode=screen` | Máy chiếu lớp học (HDMI 1 của Pi): ảnh 3D xoay, thông tin thẻ, phụ đề, câu hỏi, bảng điểm |
| Hologram | `/?mode=holo` | Màn hình nằm ngửa dưới kim tự tháp (HDMI 0 của Pi): 4 góc nhìn, chân mô hình hướng vào tâm |
| Điện thoại | `/?id=TRAN-NV01` | Người xem chạm thẻ NFC hoặc quét QR, không cài gì; có nút "Xem hologram" |

## 1. Chạy thử trên máy tính (chưa cần Pi)

```bash
cd histobox
python3 -m http.server 8000
```
Mở Chrome:
- `http://localhost:8000/` → Trang chủ dự án HistoBox.
- `http://localhost:8000/?ws=off` → bấm "Bấm để bắt đầu", rồi nút **Giả lập** ở góc dưới để cắm, rút thẻ, trả lời.
- `http://localhost:8000/?id=TRAN-SK01` → trang điện thoại (bấm F12, chọn chế độ điện thoại).
- `http://localhost:8000/?mode=holo&ws=off&id=TRAN-DT01` → xem bố cục hologram.

Thử cả hệ thống như trên Pi nhưng không cần phần cứng:
```bash
pip3 install websockets
python3 pi/reader_service.py --mock
```
Mở `http://localhost:8000/?mode=screen` và `http://localhost:8000/?mode=holo` ở 2 cửa sổ, rồi gõ vào cửa sổ lệnh: `i TRAN-NV01` (cắm thẻ), `a 1` (bấm nút B), `r` (rút thẻ).

**Phím tắt (màn chiếu):** `1 2 3` hoặc `A B C` trả lời · `Space` bỏ qua thuyết minh · `R` nghe lại · `S` bảng giả lập · `M` bật/tắt lật gương (hologram).

## 2. Cấu trúc thư mục

```
histobox/
├─ index.html            giao diện chung cho Trang chủ và 3 chế độ tương tác
├─ css/
│  ├─ app.css            màu sắc, bố cục 3 chế độ (Màn chiếu Sơn mài, Điện thoại Giấy Dó, Hologram)
│  └─ home.css           giao diện & hiệu ứng Trang chủ dự án
├─ js/
│  ├─ app.js             luồng chính: điều hướng chế độ, cắm thẻ → thuyết minh → câu hỏi → điểm → Bộ ba
│  ├─ home.js            Trang chủ: mặt Trống đồng Đông Sơn, đàn Chim Lạc, quạt thẻ 3D, trưng bày 3D trực tiếp
│  ├─ scene.js           3D: mô hình tạm, tải .glb, hologram 4 góc nhìn
│  ├─ narrator.js        giọng đọc + phụ đề từng câu
│  ├─ transport.js       nhận thẻ từ Pi (WebSocket), NFC điện thoại, giả lập
│  └─ logger.js          ghi số liệu từng lượt, xuất CSV làm minh chứng
├─ data/tran.json        gói thẻ "Đại Việt thời Trần" (3 thẻ MẪU)
├─ assets/audio|models|img   file thu âm, mô hình 3D, ảnh
├─ vendor/three/         thư viện Three.js r160 (giấy phép MIT), có sẵn để chạy không cần mạng
└─ pi/                   phần chạy trên Raspberry Pi
```

## 3. Thêm và sửa thẻ (việc của nhóm nội dung)

Mở `data/tran.json`, mỗi thẻ là một khối:

| Trường | Ý nghĩa |
|---|---|
| `card_id` | mã thẻ, dạng `TRAN-NV01` (NV nhân vật, SK sự kiện, DT di sản/di tích, DD địa danh, TD triều đại, TP tác phẩm) |
| `narration` | lời thuyết minh, mỗi câu một dòng. Có file thu âm thì ghi thêm giây bắt đầu: `{"text": "...", "t": 4.5}` |
| `audio` | đường dẫn file thu âm, ví dụ `assets/audio/TRAN-NV01.mp3`. Để trống thì dùng giọng máy hoặc chỉ chạy phụ đề |
| `hotspots` | điểm nhấn; `at` là câu thứ mấy (đếm từ 0) thì điểm nhấn sáng lên |
| `quiz` | danh sách câu hỏi; `answer` là vị trí đáp án đúng (0 = A, 1 = B, 2 = C). Mỗi lần cắm thẻ hỏi câu tiếp theo |
| `model` | file `assets/models/<mã>.glb` (dưới 2 MB, dưới 50 nghìn tam giác, nén Meshopt qua `tools/optimize-model.sh`). Để trống thì dùng mô hình tạm |
| `holo_scale` | (tùy chọn) tỉ lệ phóng to/thu nhỏ mô hình so với cỡ chuẩn, số > 0 (mặc định `1`) |
| `trust` | `quet_that` · `phuc_dung` · `minh_hoa` – nhãn độ tin cậy hiện trên màn hình |
| `credit` | ghi công tác giả mô hình (bắt buộc với giấy phép CC BY) |
| `sources` | nguồn trích dẫn để GV Lịch sử duyệt |
| `combos` | (cuối file) các bộ ba lịch sử và điểm thưởng |

**3 thẻ trong file là nội dung MẪU để chạy thử. Học sinh viết lại, giáo viên Lịch sử duyệt trước khi dùng.**

## 4. Cài lên Raspberry Pi 4

1. Dùng **Raspberry Pi Imager** cài Raspberry Pi OS 64-bit, tên người dùng `pi`.
2. Bật SPI: `sudo raspi-config` → Interface Options → SPI → Yes. Chuyển giao diện sang X11: Advanced Options → Wayland → X11. Khởi động lại.
3. Chép cả thư mục `histobox` vào `/home/pi/histobox`.
4. Cài thư viện:
   ```bash
   sudo apt install -y python3-websockets python3-spidev python3-rpi.gpio
   pip3 install --break-system-packages mfrc522
   ```
5. Đấu dây theo bảng ở đầu file `pi/reader_service.py` (đánh số chân vật lý). **RC522 chỉ cấp 3,3 V.** Còi 5 V đi qua transistor S8050.
6. Đăng ký thẻ: `python3 pi/reader_service.py --register`, cắm từng thẻ, chép UID in ra vào `pi/cards_map.json` theo dạng `"UID": "TRAN-NV01"`. Kiểm tra không có 2 thẻ trùng UID.
7. Cho dịch vụ tự chạy:
   ```bash
   sudo cp pi/histobox.service /etc/systemd/system/
   sudo systemctl enable --now histobox
   ```
8. Mở 2 cửa sổ toàn màn hình khi bật máy: thêm dòng `@/home/pi/histobox/pi/kiosk.sh` vào `~/.config/lxsession/LXDE-pi/autostart`. Sửa `HDMI0_WIDTH` trong `kiosk.sh` nếu màn hình không phải 1920 điểm ngang.

## 5. Đưa bản điện thoại lên mạng

1. Tạo kho GitHub, đẩy thư mục `histobox` lên, bật **GitHub Pages**.
2. Dùng app **NFC Tools** ghi vào chip bản ghi URL: `https://bancf.github.io/HistoBox/?id=TRAN-NV01`, rồi khóa chip.
3. In mã QR cùng địa chỉ đó lên mặt sau thẻ cho máy không có NFC.

## 6. Chưa thử trên phần cứng thật (cần kiểm tra khi có linh kiện)

- Vòng đọc thẻ RC522 và phát hiện rút thẻ (`CardReader.detect`). Thư viện `mfrc522` chỉ đọc tầng 1 của UID chip NTAG215; đủ cho 15–30 thẻ nhưng phải kiểm tra không trùng khi đăng ký.
- Đèn, còi, 3 nút trả lời (RPi.GPIO).
- Kiosk 2 màn hình (`kiosk.sh`). Nếu cửa sổ không về đúng màn hình, dùng phương án dự phòng: chỉ chạy `?mode=holo` trên Pi và mở `?mode=screen` trên laptop cùng mạng (`?ws=ws://<IP của Pi>:8765`).
- Đọc NFC ngay trong trang (Web NFC) trên Android thật.

## 7. Việc tiếp theo

- Luật "Dòng thời gian" (dùng `year_sort`), Xưởng thẻ trong Web App, lưu sẵn để chạy không mạng trên điện thoại (PWA).
- Thay 3 mô hình tạm bằng file .glb từ kho mô hình (Cọc Bạch Đằng, Gạch thời Trần… giấy phép CC BY) hoặc học sinh tự quét.

## Ghi công và kê khai AI

- Three.js © three.js authors, giấy phép MIT (`vendor/three/LICENSE.txt`).
- meshoptimizer (`meshopt_decoder.module.js`) © 2016–2022 Arseny Kapoulkine, giấy phép MIT (`vendor/three/addons/libs/MESHOPT-LICENSE.txt`).
- Phông chữ Be Vietnam Pro © 2021 The Be Vietnam Pro Project Authors (Lâm Bảo, Tony Le, ViệtAnh Nguyễn), giấy phép SIL Open Font License 1.1 (`vendor/fonts/OFL.txt`).
- Khung mã nguồn v0.1 và 3 thẻ nội dung mẫu được soạn với sự hỗ trợ của Claude (Anthropic) ngày 09/12/2026. Ghi vào bảng kê khai sử dụng AI của hồ sơ dự thi (Thể lệ, mục II.2.e).
