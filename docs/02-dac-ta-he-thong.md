# 02 – Đặc tả hệ thống HistoBox (v3, bản Raspberry Pi)

Tài liệu này là **nguồn chuẩn**. Code mâu thuẫn với tài liệu thì sửa code, hoặc sửa tài liệu và ghi lý do vào `HANDOFF-LOG.md`.

## 1. Tổng thể

```mermaid
flowchart LR
  subgraph BAN[Trên bàn chơi]
    THE[Thẻ lịch sử<br/>chip NFC NTAG215]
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

**Các gói chính thức (cập nhật 23/12/2026):** `data/tran.json` (TRAN), `data/thang-long.json` (TL), `data/dong-son.json` (DS), `data/dien-bien-phu.json` (DB), `data/ho-chi-minh.json` (HCM), `data/hau-le.json` (HL), khai báo ở `DEFAULT_PACKS` trong `js/app.js`. Địa chỉ không có `?pack=` thì web nạp **tất cả** các gói này, nên QR / chip NFC chỉ cần `https://bancf.github.io/HistoBox/?id=<card_id>` và trạm trên Pi nhận được mọi thẻ đã in. Có `?pack=` thì chỉ nạp đúng gói đó (xem thử, trình diễn). Thêm gói mới: tạo `data/<goi>.json` rồi thêm đường dẫn vào `DEFAULT_PACKS`.

| Thẻ in (mã thầy in góc phải) | `card_id` trong QR |
|---|---|
| T-001 Sát Thát | `TRAN-SK02` |
| T-003 Trận Bạch Đằng | `TRAN-SK01` |
| T-004 Lá cờ thêu sáu chữ vàng | `TRAN-DT02` |
| T-005 Tháp Phổ Minh | `TRAN-DT03` |
| TL-001 Đoan Môn | `TL-DD01` |
| DS-001 Trống đồng Đông Sơn | `DS-DT01` |
| DB-001 Lán Mường Phăng | `DB-DD01` |
| H-001 Chủ tịch Hồ Chí Minh | `HCM-NV01` |
| HL-NV01 Lê Lợi | `HL-NV01` |
| HL-SK01 Trận Chi Lăng | `HL-SK01` |

```json
{
  "pack": "TRAN", "title": "Đại Việt thời Trần", "curriculum": "Lịch sử và Địa lí 7",
  "version": "0.1.0", "sample": true, "reviewed_by": "",
  "uid_map": {},                         // tùy chọn: UID → card_id cho Web NFC khi chip không có bản ghi URL
  "cards": [{
    "card_id": "TRAN-NV01",              // <GÓI>-<NV|SK|DT|DD|TD|TP><2 số>
    "type": "NV", "title": "...", "subtitle": "...", "years": "? – 1300", "year_sort": 1288,
    "placeholder": "sword",              // sword | stakes | temple – mô hình tạm khi chưa có .glb
    "model": "assets/models/TRAN-NV01.glb",
    "holo_scale": 1,                     // tùy chọn: tỉ lệ phóng to/thu nhỏ mô hình (số > 0, mặc định 1)
    "holo_elev": 0.75,                   // tùy chọn: độ cao camera (0–2, mặc định 0.12 = nhìn gần ngang); sa bàn dùng 0.75
    "holo_video": "assets/video/TRAN-SK01.mp4", // tùy chọn: video dựng sẵn (mp4 H.264, nền đen) chiếu trước mô hình
    "era": "Trần",                       // tùy chọn: chủ đề / triều đại in trên thẻ
    "century": "XIII",                   // tùy chọn: thế kỷ / niên đại in góc trên phải
    "seal": "Trần",                      // tùy chọn: chữ trong con dấu đỏ góc tranh
    "teaser": "...",                     // tùy chọn: 2–3 dòng gợi mở mặt trước (tránh lộ đáp án quiz)
    "art_image": "assets/img/art/...",   // tùy chọn: tranh minh họa khung giữa thẻ in (và dự phòng chiếu 2D)
    "card_image": "assets/img/cards/TRAN-NV01.png", // tùy chọn: ảnh thẻ thành phẩm 53×84,6 mm (dùng cho giả lập, điện thoại)
    "holo_image": "assets/img/art/...",  // tùy chọn: ảnh PNG nền trong suốt để chiếu trực tiếp lên Hologram khi chưa có .glb
    "scene_page": "trung-bay/chi-lang/index.html", // tùy chọn: trang sa bàn 3D tương tác độc lập (HTML/three.js ngoại tuyến)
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
Mô hình `.glb`: dưới 2 MB, dưới 50 nghìn tam giác, ảnh bề mặt tối đa 1024 px, nén bằng **Meshopt** (không dùng Draco) qua `tools/optimize-model.sh` hoặc `tools/optimize-model.ps1`. Bộ giải nén `vendor/three/addons/libs/meshopt_decoder.module.js` (giấy phép MIT, chạy không mạng) được bật sẵn trong `GLTFLoader` (`js/scene.js`). Kích thước được tự co về cao 2 đơn vị, chân đặt ở gốc tọa độ; nếu thẻ khai báo `holo_scale` (số > 0, mặc định 1) thì mô hình được nhân thêm tỉ lệ này sau khi đo bán kính chuẩn của camera hologram để phóng to/thu nhỏ thực sự. Với thẻ chưa có `.glb` nhưng khai báo `holo_image` (ảnh PNG nền trong suốt) hoặc `art_image`, `js/scene.js` tự chiếu ảnh đó dưới dạng tấm hologram phát sáng hai mặt quay 360° trên cả sân khấu 3D lẫn 4 ô Pepper's ghost.

**Mô hình có chuyển động:** nếu file `.glb` chứa các đoạn chuyển động (glTF animation, ví dụ sa bàn trận Bạch Đằng dựng bằng `tools/blender/sa_ban_bach_dang.py`), `js/scene.js` phát tất cả các đoạn cùng lúc và lặp lại mãi (`THREE.AnimationMixer`). Các đoạn nên dài bằng nhau để lặp khớp.

**Video dựng sẵn (`holo_video`):** khi cắm thẻ, `js/scene.js` chiếu video trước (tắt tiếng để trình duyệt cho tự phát; thuyết minh vẫn phát riêng): hologram chiếu cùng video vào 4 ô, lật gương như mô hình, mỗi ô chỉ giữ phần trong tam giác mặt kim tự tháp (giữa 2 đường chéo qua tâm) nên chữ trong video nên đặt ở mép trên khung hình; màn chiếu/điện thoại chiếu giữa khung. Hết video (hoặc chạm vào sân khấu để bỏ qua) thì chuyển sang mô hình 3D xoay được. Video nên vuông, nền đen, 720×720, H.264, dưới 15 MB (Pi 4 giải mã bằng phần mềm). Mô hình nằm bẹt như sa bàn khai báo thêm `holo_elev` (vd. 0.75) để camera hologram, màn chiếu và điện thoại nhìn chếch từ trên xuống; thẻ không khai báo giữ góc nhìn cũ.

**Trang sa bàn 3D tương tác (`scene_page`):** với các sa bàn dựng thành trang HTML/three.js độc lập (ví dụ `trung-bay/chi-lang/index.html`), thẻ khai báo đường dẫn tương đối ở trường `scene_page` (chạy ngoại tuyến, được `tools/validate_pack.py` kiểm tra tệp tồn tại). Ở Web App (`?id=` và màn chiếu), khi mở thẻ có `scene_page` sẽ hiện nút "Mở sa bàn 3D tương tác" để mở trang đó trong cùng tab; trên Phòng trưng bày 3D trang chủ, chọn tab tương ứng sẽ ẩn canvas và nạp lười trang sa bàn vào `<iframe>` kèm nút "Mở toàn màn hình".

### 4b. Quy chuẩn thiết kế và in thẻ lịch sử (HistoBox Card Spec, bản 12/12/2026)
- **Phôi thẻ:** thẻ nhựa PVC trắng trơn có sẵn chip **NFC NTAG215**, cỡ thẻ ATM (CR80) **54 × 85,6 mm**, góc bo R ≈ 3,2 mm. Thẻ dùng **dọc**. Chip nằm trong thẻ, không cần dán chip.
- **Cách in:** in **decal** trên máy in thường, cắt rời rồi dán lên 2 mặt phôi. Decal nhỏ hơn phôi 0,5 mm mỗi cạnh để mép không bong:
  - Kích thước thành phẩm (đường cắt) của decal: **53 × 84,6 mm**, góc bo R 2,7 mm → **626 × 999 px** ở 300 DPI.
  - File in có **tràn lề 1,5 mm** mỗi cạnh: **56 × 87,6 mm** → **662 × 1035 px**.
  - **Vùng an toàn:** chữ, mã QR, mã thẻ nằm cách đường cắt ít nhất **2,5 mm**.
  - Cỡ chữ: nhãn nhỏ (loại thẻ, "THẾ KỶ") 21 px ≈ 5 pt; chữ mô tả nghiêng tối đa 18,5 px (4,4 pt) như mẫu 04, tự co khi dài (công cụ báo cỡ chữ thực tế). Viết ngắn (90–110 ký tự) thì chữ to hơn.
- **Bản thiết kế gốc:** bộ phôi chuẩn của thầy Bằng `HistoBox_NTAG215_PhoiChuan_300DPI` (12/12/2026; bản gốc để ngoài kho code, ở `BUILD/HistoBox/thiet-ke/`), vẽ ở khổ thẻ 54 × 85,6 mm + tràn lề 2 mm = **58 × 89,6 mm (686 × 1059 px)**. Chép vào dự án: `assets/img/card-kit/front-frame-ntag215-58x89.6mm.png` (= phôi 01, khung có ô tranh trong suốt 129, 304 → 556, 627), `assets/img/card-kit/back-ntag215-58x89.6mm.png` (= phôi 03, **mặt sau** vẽ 1:1, không co, không cắt, không thêm lề). Mẫu đối chiếu: phôi 04 (thẻ Sát Thát). Biểu tượng NFC mặt sau mặc định tắt vì bản gốc không có. File in decal là phần giữa 662 × 1035 px của bản thiết kế (lùi vào 1 mm mỗi cạnh).
- **Mặt trước (tọa độ trên bản 686 × 1059, xem hằng `L` trong `tools/card-studio.html`):** nền giấy dó, viền đỏ son thếp vàng hoa văn chữ Vạn, từ trên xuống:
  1. Hàng đầu: nhãn loại thẻ góc trái, dùng nguyên bộ 6 nhãn thầy Bằng vẽ (`HistoBox_Bo6NhanPhanLoai_TrongSuot_300DPI` → `assets/img/card-kit/nhan/`, 680 × 620 px, co đều × 0,1367, đặt ở 99, 94): `SK` Sự kiện · `NV` Nhân vật · `DD` Địa danh · `DT` Di sản (mã cũ của di tích, giữ nguyên) · `TD` Triều đại · `TP` Tác phẩm, ô "Chủ đề" ở giữa, "THẾ KỶ" + `century` góc phải.
  2. Tên triều đại/gói (`era`) chữ có chân, đậm, đỏ son, cỡ lớn.
  3. Khung tranh giữa (`art_image` hoặc chữ thư pháp), con dấu đỏ (`seal`) góc dưới phải khung.
  4. Tên thẻ (`title`) chữ có chân, đậm, màu mực đen.
  5. Đường hoa sen phân cách.
  6. Chân thẻ: **mã QR in thẳng trên nền giấy** (không ô trắng) ở góc dưới trái, cạnh **11,2 mm** (132 px, đặt ở 111, 784 đúng như mẫu 04), mức sửa lỗi M, vùng trống quanh QR ≥ 1,5 mm, trỏ tới `https://bancf.github.io/HistoBox/?id=<card_id>`; bên phải là hộp mô tả gợi mở (`teaser`, 90–135 ký tự, **chữ có chân nghiêng, căn giữa theo chiều dọc** như mẫu 04, không lộ đáp án `quiz`); mã thẻ `card_id` góc dưới phải.
- **Mặt sau đồng nhất 100% cho cả bộ:** trống đồng Đông Sơn + bản đồ Việt Nam (có Hoàng Sa, Trường Sa, Biển Đông) + chữ `HistoBox` + biểu tượng sóng NFC nhỏ. Không có QR, không có chữ riêng của từng thẻ, để úp thẻ không nhận ra thẻ nào.
- **Phông chữ:** chữ có chân (tên triều đại, tên thẻ, mô tả) dùng **Noto Serif** chép sẵn trong `vendor/fonts/` (giấy phép SIL OFL 1.1), nên máy nào in ra cũng giống nhau và chạy không mạng. Chữ nhãn phụ dùng Be Vietnam Pro trong `vendor/fonts/`.
- **Họa tiết:** không vẽ lại khung bằng code; công cụ đặt tranh vào ô trong suốt rồi phủ phôi khung lên, sau đó viết chữ, QR, mã thẻ theo tọa độ của ảnh mẫu. Hai tranh mẫu (Sát Thát, Hùng Vương) được cắt lệch về mép phải để hiện đủ dấu đỏ.
- **Dàn trang A4 decal:** 3 × 3 = **9 thẻ/trang**, ô 56 × 87,6 mm (gồm tràn lề), cách nhau 4 mm, có vạch cắt ở 4 góc đường cắt 53 × 84,6 mm. Trang mặt trước và trang mặt sau in riêng (decal dán từng mặt nên không cần căn in 2 mặt). In **Actual size / 100 %**, không co giãn.
- **Công cụ sản xuất:** `tools/card-studio.html` (chạy không mạng, mở thẳng bằng `file://`) đọc `data/*.json`, xem trước, xuất PNG 300 DPI từng thẻ (mặt trước, mặt sau, ảnh thẻ cho Web App `card_image`), và xuất trang A4 mặt trước / mặt sau.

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
| Đầu đọc RC522 13,56 MHz | SPI: SDA→GPIO8, SCK→11, MOSI→10, MISO→9, RST→25; nguồn 3,3 V | đọc thẻ NTAG215 trong khe | 30–50 nghìn |
| LED RGB + 3 điện trở 220 Ω | GPIO 5, 6, 26 | vàng: chờ; xanh: đúng; đỏ: sai | khoảng 10 nghìn |
| Còi chủ động 5 V + transistor S8050 | GPIO 23 | bíp khi nhận thẻ | khoảng 10 nghìn |
| Loa mini có ampli | jack 3,5 mm, nguồn USB | phát giọng đọc | 100–200 nghìn |
| 2 cáp micro-HDMI sang HDMI | micro-HDMI 0 và 1 | ra 2 màn hình | 120–200 nghìn |
| Màn hình máy tính cũ 19–22 inch | HDMI 0 | đặt nằm ngửa dưới kim tự tháp | mượn phòng máy |
| Kim tự tháp mica trong 2–3 mm | — | đáy khoảng 21 cm, đỉnh 3,5 cm, cao 12 cm | 150–300 nghìn |
| Khung hộp, mái che đen, khe thẻ | — | che sáng, giữ kim tự tháp, giấu dây | 150–300 nghìn |
| Máy chiếu của lớp | HDMI 1 | phụ đề, câu hỏi, bảng điểm | có sẵn |
| Dây cắm, mạch hàn, ốc | GPIO | đấu nối gọn trong hộp | 50–100 nghìn |
| 15 thẻ PVC NFC NTAG215 trắng 54 × 85,6 mm + giấy decal A4 in 2 mặt | — | 9 thẻ thi và thẻ dự phòng | kiểm giá khi mua |
| Kim tự tháp mica nhỏ cho điện thoại | — | đáy 6 cm, đỉnh 1 cm, cao 3,5 cm; phát cho khách | 20–50 nghìn mỗi cái |
| 3 nút nhấn (A, B, C) | GPIO 17, 27, 22 (chân 11, 13, 15), chân kia nối GND | trả lời câu hỏi ngay trên hộp | khoảng 5 nghìn mỗi nút · **chờ thầy Bằng duyệt** |

## 7. Bản trên mạng cho điện thoại
- Đăng kho lên GitHub Pages. Chip NFC ghi bản ghi URL `https://bancf.github.io/HistoBox/?id=TRAN-NV01` (kho `github.com/BANCF/HistoBox`; chữ hoa thường phải đúng) bằng app **NFC Tools**, rồi khóa chip. Mặt trước thẻ (góc dưới trái) in mã QR cùng địa chỉ; mặt sau giữ đồng nhất cho cả bộ thẻ để không lộ thẻ khi rút úp.
- Điện thoại: Android tự mở link khi chạm; iPhone XS trở lên hiện thông báo để bấm. Web NFC (đọc ngay trong trang) chỉ có trên Chrome Android.
- Trang điện thoại tự xử lý: nút "Xem hologram" vừa vào hologram vừa phát tiếng (trình duyệt chặn tự phát), Wake Lock giữ màn sáng, xin toàn màn hình.
