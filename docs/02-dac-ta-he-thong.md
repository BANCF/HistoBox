# 02 – Đặc tả hệ thống HistoBox (v3, bản Raspberry Pi)

Tài liệu này là **nguồn chuẩn**. Code mâu thuẫn với tài liệu thì sửa code, hoặc sửa tài liệu và ghi lý do vào `HANDOFF-LOG.md`.

## 1. Tổng thể

```mermaid
flowchart LR
  subgraph BAN[Trên bàn chơi]
    THE[Thẻ lịch sử<br/>chip NFC NTAG213]
    BC[Bàn cờ A3, xúc xắc]
  end
  subgraph HOP[Hộp HistoBox - Raspberry Pi 4]
    RC[RC522<br/>đầu đọc thẻ] --> SV[reader_service.py<br/>Python]
    BTN[3 nút A B C] --> SV
    SV --> LED[Đèn RGB, còi]
    SV -- WebSocket :8765 --> W1
    SV -- WebSocket :8765 --> W2
    SV -- HTTP :8000 --> W1 & W2
    W1[Chromium kiosk<br/>?mode=holo] --> HD0[HDMI 0: màn hình nằm ngửa<br/>+ kim tự tháp mica]
    W2[Chromium kiosk<br/>?mode=screen] --> HD1[HDMI 1: máy chiếu<br/>phụ đề, câu hỏi, điểm]
  end
  subgraph DT[Điện thoại người xem]
    PH[Trình duyệt<br/>?id=TRAN-NV01] --> PHH[Chế độ hologram<br/>+ kim tự tháp nhỏ]
  end
  THE -- cắm vào khe --> RC
  THE -- chạm NFC / quét QR --> PH
  GP[GitHub Pages<br/>bản Web App trên mạng] --> PH
  ND[Gói thẻ JSON<br/>HS viết, GV duyệt] --> SV
  ND --> GP
```

Đã cắt khỏi bản thi: AR trên điện thoại, kết nối Wi-Fi/MQTT nhiều trạm, đọc NDEF ngay trên trạm, phụ đề chạy từng chữ, ESP32 (thay bằng Pi).

## 2. Web App – 3 chế độ, cùng một mã nguồn

| Chế độ | URL | Hiển thị | Nguồn thẻ |
|---|---|---|---|
| Màn chiếu | `/?mode=screen` (mặc định) | 3D xoay được, thông tin thẻ, điểm nhấn, phụ đề, câu hỏi, điểm các đội, Bộ ba | WebSocket trạm; bảng giả lập |
| Hologram | `/?mode=holo` | Nền đen, 4 góc nhìn quanh tâm, chân mô hình hướng vào tâm, lật gương | WebSocket trạm |
| Điện thoại | `/?id=<card_id>` | Như màn chiếu thu gọn + nút "Nghe thuyết minh", "Xem hologram", "Chạm thẻ khác (NFC)" | URL; Web NFC (Android) |

Tham số URL khác: `ws=<địa chỉ>` hoặc `ws=off` (tắt kết nối trạm) · `autostart=1` (bỏ màn "Bấm để bắt đầu", dùng cho kiosk có cờ autoplay) · `pack=<đường dẫn json>` (đổi gói thẻ).

Phím tắt màn chiếu: `1 2 3` / `A B C` trả lời · `Space` bỏ qua thuyết minh · `R` nghe lại · `S` bảng giả lập · `M` lật gương hologram · `Esc` thoát hologram (điện thoại).

### Luồng một lượt
1. `insert` → hiện mô hình (file `.glb` nếu có, không thì mô hình tạm), thông tin, nhãn độ tin cậy, điểm nhấn. Ghi số liệu `cam_the`. Kiểm tra Bộ ba.
2. Thuyết minh: file thu âm (`audio`) → nếu lỗi thì giọng máy tiếng Việt (nếu trình duyệt có) → nếu không có thì chỉ chạy phụ đề theo thời gian. Phụ đề hiện từng câu; điểm nhấn sáng khi tới câu `at`.
3. Hết thuyết minh (hoặc bấm Bỏ qua) → câu hỏi. Mỗi lần cắm cùng một thẻ thì hỏi câu tiếp theo trong `quiz`.
4. Trả lời (chuột, phím, nút trên hộp) → đúng +10 điểm cho đội đang chơi; gửi `feedback` cho trạm; gửi `relay` để cửa sổ hologram nháy viền. Ghi `tra_loi` kèm thời gian trả lời (ms).
5. `remove` → về màn chờ; nếu đội đã trả lời thì chuyển lượt.
6. **Bộ ba lịch sử:** 3 thẻ cắm gần nhất (khác nhau) trùng đúng một `combos` → cộng `bonus` (mặc định 30), hiện thông báo lớn, gửi `feedback: combo`, xóa lịch sử.

### Hologram (`js/scene.js`, `_renderHolo`)
- Vùng vuông S = cạnh ngắn màn hình; ô trống giữa = 12% S; mỗi góc nhìn là ô vuông cạnh (S − ô giữa)/2 ở trên, phải, dưới, trái.
- Camera mỗi ô đặt ở phương vị 0°, 90°, 180°, −90°; xoay khung (roll) 0, −90°, 180°, +90° để **chân mô hình hướng vào tâm**.
- **Lật gương** bằng ma trận chiếu (mặc định bật) vì ảnh phản chiếu trên mica bị ngược. Mọi vật liệu đặt `DoubleSide`.
- `autoClear = false`, chỉ xóa độ sâu từng ô để 4 ô không xóa nhau. Khoảng cách camera = max(5,5; 6 × bán kính mô hình) để mô hình không lấn sang ô bên cạnh.
- Kim tự tháp: tỉ lệ đỉnh : đáy : cao = 1 : 6 : 3,5. Điện thoại: đáy 6 cm, đỉnh 1 cm, cao 3,5 cm. Màn 20 inch: đáy khoảng 21 cm, đỉnh 3,5 cm, cao 12 cm, mica 2–3 mm.

### Ghi số liệu thử nghiệm (`js/logger.js` và `tools/stats.html`)
- Số liệu được lưu cục bộ trong `localStorage` (`histobox_log_v1` cho danh sách dòng, `histobox_log_meta_v1` cho mã buổi và nhóm nhập ở bảng giả lập `#sim`, đều bọc `try/catch`). Không thu thập họ tên hay thông tin cá nhân học sinh; giao diện nhắc chỉ nhập mã buổi và mã nhóm.
- Xuất CSV gồm BOM UTF-8 (`\uFEFF`), phân cách bằng dấu phẩy `,`, xuống dòng CRLF (`\r\n`) để Excel mở đúng tiếng Việt. Dòng cũ lưu trước khi có cột mới sẽ để trống ở hai cột mới.
- 12 cột CSV theo thứ tự: `thoi_gian`, `che_do`, `ma_buoi`, `nhom`, `doi`, `the`, `su_kien`, `cau_hoi`, `chon`, `dung` (`1` = đúng, `0` = sai, rỗng với sự kiện không phải trả lời), `ms` (thời gian trả lời tính bằng mili-giây), `ghi_chu`.
- Các giá trị `su_kien`: `cam_the`, `tra_loi`, `rut_the`, `bo_ba`, `the_la`, `the_khong_co`.
- Công cụ tổng hợp không cần mạng `tools/stats.html` mở được trực tiếp bằng `file://`, đọc một hoặc nhiều file CSV, lọc theo `ma_buoi` và `nhom`, chỉ tính các dòng `su_kien = tra_loi` để thống kê theo thẻ, theo đội, theo nhóm và xuất bảng kết quả ra CSV.

## 3. Giao thức WebSocket (cổng 8765, JSON, mỗi tin một đối tượng)

**Trạm → Web App**
```json
{"evt":"hello","station":"HB-01"}
{"evt":"insert","card":"TRAN-NV01","uid":"88:04:A2:8F"}
{"evt":"remove"}
{"evt":"unknown","uid":"88:04:11:22"}
{"evt":"answer","choice":0}
```
Khi một cửa sổ mới kết nối mà đang có thẻ cắm, trạm gửi lại `insert` ngay.

**Web App → Trạm**
```json
{"cmd":"feedback","result":"correct"}      // correct | wrong | combo  → đèn, còi
{"relay":{"evt":"result","result":"correct"}}  // trạm chuyển nguyên phần relay cho các cửa sổ khác
```

## 4. Gói thẻ (`data/<goi>.json`)

```json
{
  "pack": "TRAN", "title": "Đại Việt thời Trần", "curriculum": "Lịch sử và Địa lí 7",
  "version": "0.1.0", "sample": true, "reviewed_by": "",
  "uid_map": {},                         // tùy chọn: UID → card_id cho Web NFC khi chip không có bản ghi URL
  "cards": [{
    "card_id": "TRAN-NV01",              // <GÓI>-<NV|SK|DT><2 số>
    "type": "NV", "title": "...", "subtitle": "...", "years": "? – 1300", "year_sort": 1288,
    "placeholder": "sword",              // sword | stakes | temple – mô hình tạm khi chưa có .glb
    "model": "assets/models/TRAN-NV01.glb",
    "holo_scale": 1,                     // tùy chọn: tỉ lệ phóng to/thu nhỏ mô hình (số > 0, mặc định 1)
    "audio": "assets/audio/TRAN-NV01.mp3",
    "trust": "phuc_dung",                // quet_that | phuc_dung | minh_hoa
    "credit": "Tên mô hình – Tác giả, Sketchfab, CC BY 4.0",
    "narration": ["câu 1", {"text": "câu 2", "t": 6.5}],   // t = giây bắt đầu trong file thu âm
    "hotspots": [{"label": "...", "at": 2}],                // sáng khi đọc tới câu thứ at (đếm từ 0)
    "quiz": [{"q": "...", "options": ["A", "B", "C"], "answer": 1}],
    "related": ["TRAN-SK01"], "sources": ["SGK ... bài ..."]
  }],
  "combos": [{"id": "C1", "name": "...", "cards": ["TRAN-NV01", "TRAN-SK01", "TRAN-DT01"], "bonus": 30}]
}
```
Mô hình `.glb`: dưới 2 MB, dưới 50 nghìn tam giác, ảnh bề mặt tối đa 1024 px, nén bằng **Meshopt** (không dùng Draco) qua `tools/optimize-model.sh` hoặc `tools/optimize-model.ps1`. Bộ giải nén `vendor/three/addons/libs/meshopt_decoder.module.js` (giấy phép MIT, chạy không mạng) được bật sẵn trong `GLTFLoader` (`js/scene.js`). Kích thước được tự co về cao 2 đơn vị, chân đặt ở gốc tọa độ; nếu thẻ khai báo `holo_scale` (số > 0, mặc định 1) thì mô hình được nhân thêm tỉ lệ này sau khi đo bán kính chuẩn của camera hologram để phóng to/thu nhỏ thực sự.

## 5. Dịch vụ trên Pi (`pi/reader_service.py`)
- Đọc RC522 mỗi 0,15 giây: đánh thức thẻ (WUPA), chống va chạm, chọn thẻ, cho nghỉ (HALT). Mất thẻ 3 vòng liên tiếp → `remove`.
- UID (tầng 1, dạng `88:04:A2:8F`) → `card_id` theo `pi/cards_map.json`, đọc lại file mỗi lần cắm thẻ (sửa không cần khởi động lại). UID lạ → `unknown`, đèn đỏ nháy.
- Hiệu ứng: chờ = vàng · cắm thẻ = xanh lá + 1 bíp · đúng = xanh + 2 bíp · sai = đỏ + bíp dài · Bộ ba = đổi màu liên tục + 3 bíp.
- Phục vụ thư mục gốc kho ở `http://localhost:8000`.
- Chế độ: `--mock` (gõ lệnh thay thẻ), `--register` (chỉ in UID), `--no-http`.
- Tự chạy: `pi/histobox.service` (systemd). Hai cửa sổ kiosk: `pi/kiosk.sh` (X11, Chromium `--kiosk --autoplay-policy=no-user-gesture-required`, cửa sổ 2 đặt ở x = chiều ngang HDMI 0).

### Sơ đồ chân (đánh số vật lý BOARD)
| Thiết bị | Chân Pi |
|---|---|
| RC522 | SDA→24, SCK→23, MOSI→19, MISO→21, RST→22, **3,3V→1**, GND→6 |
| LED RGB chung cực âm (qua 220 Ω) | đỏ→29 (GPIO5), xanh lá→31 (GPIO6), xanh dương→37 (GPIO26) |
| Còi chủ động 5 V qua transistor S8050 | 16 (GPIO23) |
| Nút A, B, C (kéo lên trong, nhấn nối GND) | 11 (GPIO17), 13 (GPIO27), 15 (GPIO22) |

## 6. Linh kiện Hộp HistoBox (giá ước tính, cần khảo sát lại)

Tổng khoảng 3–3,5 triệu đồng một hộp, chưa gồm màn hình mượn phòng máy và máy chiếu có sẵn.

| Bộ phận | Nối vào Pi | Vai trò | Giá (ước tính) |
|---|---|---|---|
| Raspberry Pi 4 Model B 4 GB | — | đọc thẻ, chạy Web App, xuất 2 màn hình | 1,6–2 triệu |
| Nguồn 5 V 3 A USB-C chính hãng | cổng USB-C | nguồn ổn định, tránh treo máy | 150–250 nghìn |
| Thẻ nhớ microSD 32 GB (A1) | khe thẻ nhớ | hệ điều hành, Web App, nội dung | 100–150 nghìn |
| Vỏ Pi có quạt tản nhiệt | — | chống nóng khi chạy 3D lâu | 100–200 nghìn |
| Đầu đọc RC522 13,56 MHz | SPI: SDA→GPIO8, SCK→11, MOSI→10, MISO→9, RST→25; nguồn 3,3 V | đọc thẻ NTAG213 trong khe | 30–50 nghìn |
| LED RGB + 3 điện trở 220 Ω | GPIO 5, 6, 26 | vàng: chờ; xanh: đúng; đỏ: sai | khoảng 10 nghìn |
| Còi chủ động 5 V + transistor S8050 | GPIO 23 | bíp khi nhận thẻ | khoảng 10 nghìn |
| Loa mini có ampli | jack 3,5 mm, nguồn USB | phát giọng đọc | 100–200 nghìn |
| 2 cáp micro-HDMI sang HDMI | micro-HDMI 0 và 1 | ra 2 màn hình | 120–200 nghìn |
| Màn hình máy tính cũ 19–22 inch | HDMI 0 | đặt nằm ngửa dưới kim tự tháp | mượn phòng máy |
| Kim tự tháp mica trong 2–3 mm | — | đáy khoảng 21 cm, đỉnh 3,5 cm, cao 12 cm | 150–300 nghìn |
| Khung hộp, mái che đen, khe thẻ | — | che sáng, giữ kim tự tháp, giấu dây | 150–300 nghìn |
| Máy chiếu của lớp | HDMI 1 | phụ đề, câu hỏi, bảng điểm | có sẵn |
| Dây cắm, mạch hàn, ốc | GPIO | đấu nối gọn trong hộp | 50–100 nghìn |
| 15 chip NTAG213 Ø 25 mm + in thẻ | — | 9 thẻ thi và thẻ dự phòng | 100–200 nghìn |
| Kim tự tháp mica nhỏ cho điện thoại | — | đáy 6 cm, đỉnh 1 cm, cao 3,5 cm; phát cho khách | 20–50 nghìn mỗi cái |
| 3 nút nhấn (A, B, C) | GPIO 17, 27, 22 (chân 11, 13, 15), chân kia nối GND | trả lời câu hỏi ngay trên hộp | khoảng 5 nghìn mỗi nút · **chờ thầy Bằng duyệt** |

## 7. Bản trên mạng cho điện thoại
- Đăng kho lên GitHub Pages. Chip NFC ghi bản ghi URL `https://<tên>.github.io/<kho>/?id=TRAN-NV01` bằng app **NFC Tools**, rồi khóa chip. Mặt sau thẻ in QR cùng địa chỉ.
- Điện thoại: Android tự mở link khi chạm; iPhone XS trở lên hiện thông báo để bấm. Web NFC (đọc ngay trong trang) chỉ có trên Chrome Android.
- Trang điện thoại tự xử lý: nút "Xem hologram" vừa vào hologram vừa phát tiếng (trình duyệt chặn tự phát), Wake Lock giữ màn sáng, xin toàn màn hình.
