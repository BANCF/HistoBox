# Bảng kiểm soát sản phẩm HistoBox

Cập nhật: 14/12/2026 (Antigravity tổng kết phần Trang chủ & giao diện Web; giữ rà soát dự án 13/12 của Claude). Hạn chốt tính năng 20/12/2026, hạn nộp 25/12/2026.

Ký hiệu: ✅ đã có · 🟡 có nhưng chưa xong / chưa duyệt · ❌ chưa có · ⚠️ cần lưu ý

---

## 1. Thẻ (mỗi thẻ cần đủ 6 thứ mới dùng được)

| Mã thẻ | Tên | Thiết kế in (mặt trước) | Chip NFC đã đăng ký | Lời thuyết minh + câu hỏi | Mô hình 3D | Âm thanh | GV Sử duyệt |
|---|---|---|---|---|---|---|---|
| TRAN-NV01 | Trần Hưng Đạo | ❌ | ❌ | ✅ 5 đoạn, 2 câu hỏi | ✅ tượng (CC BY) | 🟡 giọng đọc máy | ❌ |
| TRAN-SK01 | Chiến thắng Bạch Đằng | ❌ | ❌ | ✅ 5 đoạn, 2 câu hỏi | ✅ cọc Bạch Đằng (CC BY). Sa bàn mới chưa gắn | 🟡 giọng đọc máy | ❌ |
| TRAN-DT01 | Đền Kiếp Bạc | ❌ | ❌ | ✅ 4 đoạn, 2 câu hỏi | ❌ | 🟡 giọng đọc máy | ❌ |
| TRAN-SK02 | Sát Thát (gói trình diễn) | ✅ `assets/img/cards/TRAN-SK02.png` | ❌ | ✅ 4 đoạn, 2 câu hỏi | 🟡 đã có 3D cánh tay Sát Thát, chưa gắn | 🟡 giọng đọc máy | ❌ |
| VL-NV01 | Hùng Vương (thẻ mẫu) | ✅ `assets/img/cards/VL-NV01.png` | ❌ | ❌ chưa có trong gói thẻ | ❌ | ❌ | ❌ |

Thẻ in chung:
- ✅ Mặt sau: `assets/img/cards/back.png`.
- ✅ Khung mặt trước, mặt sau cỡ NTAG215 58 × 89,6 mm và 6 nhãn loại thẻ: `assets/img/card-kit/`.

Về chip NFC:
- ⚠️ `pi/cards_map.json` mới có 3 UID **mẫu**. Chưa có chip thật nào được đăng ký.
- Muốn đăng ký: chạy `reader_service.py --register` trên Pi, quẹt từng thẻ để lấy UID rồi điền vào file.

Về âm thanh:
- Đã có `assets/audio/bg-home.mp3` (nhạc nền Trang chủ *Hào khí Việt Nam*, chỉ dùng trình diễn; cần xin phép tác giả hoặc đổi bản CC0 trước khi nộp công khai).
- Thuyết minh thẻ hiện vẫn dùng giọng đọc máy của trình duyệt (`js/narrator.js`). Chưa có file thu âm giọng học sinh cho các thẻ.

⚠️ **Danh sách 9 thẻ và 3 bộ ba (combo) chưa chốt.** Việc T03 đang chờ thầy gửi danh sách.

---

## 2. Mô hình 3D

### 2a. Đã gắn vào thẻ (chạy được trong app)

| File | Nội dung | Nguồn, giấy phép | Kích thước | Kiểm tra |
|---|---|---|---|---|
| `assets/models/TRAN-NV01.glb` | Tượng Trần Hưng Đạo | Sketchfab, WaitingPony750, CC BY 4.0 | 43.198 tam giác, 0,68 MB | ✅ holo + điện thoại · ❌ chưa đo trên Pi |
| `assets/models/TRAN-SK01.glb` | Cọc Bạch Đằng 1288 | Sketchfab, Atlantic Truong, CC BY 4.0 | đạt ngưỡng | ✅ holo + điện thoại · ❌ chưa đo trên Pi |

### 2b. Đã làm xong, CHƯA gắn vào thẻ (đang xem thử qua `data/_xem-sa-ban.json`)

| File (trong `assets/models/nguon/`) | Nội dung | Kiểu | Nguồn, giấy phép | Kích thước | Trạng thái |
|---|---|---|---|---|---|
| `_blender/sa-ban-bach-dang-nhe.glb` | Sa bàn trận Bạch Đằng 1288, có hoạt cảnh: thủy triều, thuyền, cọc, bè lửa | Giống thật (ảnh CC0 + nướng ảnh) | Tự dựng; nền sông OSM (ODbL) | 44.894 tam giác, 1,60 MB | 🟡 chờ thầy duyệt lần cuối + GV Sử duyệt bố cục |
| `_blender/thap-pho-minh.glb` | Tháp Phổ Minh (Nam Định, 1305) | Giống thật | Tự dựng | 6.900 tam giác, 0,79 MB | 🟡 thầy đã xem; chờ GV Sử duyệt |
| `_blender/doan-mon.glb` | Đoan Môn, Hoàng thành Thăng Long | Giống thật | Tự dựng | khoảng 3.000 tam giác, 0,81 MB | 🟡 thầy đã xem. ⚠️ Đây là dáng Lê – Nguyễn, không phải thời Trần |
| `tuong-bac-ho-nen.glb` | Tượng Bác Hồ (bản quét ảnh thật) | Giống thật | Sketchfab, Mr. Mushi, **CC BY-NC-SA 4.0** | 43.194 tam giác, 0,67 MB | 🟡 ⚠️ chỉ dùng trình diễn; không dùng nếu bán hoặc thu phí. Địa điểm tượng cần GV Sử xác nhận |
| `_blender/lan-muong-phang.glb` | Lán Đại tướng Võ Nguyên Giáp ở Mường Phăng: lán tranh, tảng đá, cửa hầm, cây | Giống thật | Tự dựng; vân vật liệu Poly Haven CC0 | 12.760 tam giác, 1,55 MB | 🟡 holo + điện thoại không lỗi; chờ thầy xem, chờ GV Sử duyệt |
| `_blender/co-sau-chu-vang.glb` | Lá cờ thêu sáu chữ vàng 破強敵報皇恩, cờ bay phấp phới (lặp 2 giây) | Giống thật | Tự dựng; vải, gỗ, đá Poly Haven CC0 | 6.058 tam giác, 0,48 MB | 🟡 holo + điện thoại không lỗi; ⚠️ màu đỏ – chữ vàng theo truyện, không theo sử |
| `_blender/canh-tay-sat-that.glb` | Cánh tay thích chữ 殺韃 (Sát Thát), ống tay áo vải nâu, đế gỗ | Giống thật (da từ bản quét người thật) | Cánh tay từ "Generic Man", Scanlab Photogrammetry, **CC BY 4.0** (phải ghi công) | 37.300 tam giác, 0,34 MB | 🟡 holo + điện thoại không lỗi; chờ thầy xem |
| `trong-dong-dong-son-nen.glb` | Trống đồng Đông Sơn (hoa văn mặt trống, thân, chân) | Giống thật (đã tô lại màu đồng thau có gỉ xanh) | Sketchfab, ndnguyen3d, **CC BY 4.0** (phải ghi công) | 9.712 tam giác, 1,14 MB | 🟡 chưa thử trong app (máy chủ web đang tắt); ⚠️ mô hình dựng minh họa, chưa rõ phỏng theo trống nào |

### 2c. Chưa có

| Nội dung | Ghi chú |
|---|---|
| Đền Kiếp Bạc (TRAN-DT01) | Chưa làm |

### 2d. File gốc và nguyên liệu (không đưa lên Pi)

- `assets/models/nguon/*-goc.glb`: bản tải về chưa nén (cọc 57 MB, Trần Hưng Đạo 84 MB, tượng Bác 10 MB) `generic_man.glb` (65 MB, CC BY, nguồn cánh tay Sát Thát) và `trong-dong-dong-son-goc.glb` (16,5 MB, CC BY).
- `assets/models/nguon/_vat-lieu/`: 13 bộ ảnh bề mặt CC0 của Poly Haven. Nguồn ghi ở `NGUON-CC0.txt`.
- `assets/models/nguon/NGUON.md`: bảng nguồn và ghi công bắt buộc.
- Script dựng mô hình, chạy lại được: `tools/blender/` gồm `sa_ban_bach_dang.py`, `thap_pho_minh.py`, `doan_mon.py`, `lan_muong_phang.py`, `co_sau_chu_vang.py`, `canh_tay_sat_that.py`, `trong_dong_that.py`, `vat_lieu_that.py`.
- ⚠️ Các file `.blend` trong `_blender/` là bản cũ kiểu hoạt hình. Muốn có bản mới thì chạy lại script.

---

## 3. Video

| File | Nội dung | Trạng thái |
|---|---|---|
| `assets/video/sa-ban-bach-dang.mp4` | Video 36 giây sa bàn Bạch Đằng cho hologram | 🟡 ⚠️ bản cũ kiểu hoạt hình, chưa gắn thẻ. Thầy cho tạm hoãn; cần render lại kiểu giống thật |
| `docs/video/huong-dan-lap-rap.mp4` | Video hướng dẫn lắp ráp | ✅ có. ⚠️ chưa quyết có đưa lên git không (15 MB) |

---

## 4. Phần mềm

| Phần | File | Trạng thái |
|---|---|---|
| Trang chủ dự án (`/`) – Trống đồng xoay, Chim Lạc, trưng bày 3D, nhạc nền | `index.html`, `css/home.css`, `js/home.js`, `assets/img/art/trong-dong-dong-son.png`, `assets/img/art/chim-lac.png`, `assets/audio/bg-home.mp3` | ✅ chạy không mạng trên máy tính (14/12). ❌ chưa thử Pi / điện thoại thật |
| Web App: 3 chế độ hologram, màn chiếu, điện thoại | `index.html`, `js/`, `css/` | ✅ đồng bộ Sơn mài (Màn chiếu) & Giấy Dó (Điện thoại), giữ Hologram đen (14/12). ❌ chưa thử trên Pi |
| Phát video trong hologram (`holo_video`) | `js/scene.js`, `js/app.js` | ✅ |
| Ánh sáng giống thật (ACES + bầu trời) | `js/scene.js` | ✅ 13/12 |
| Chạy không mạng (Three.js, phông chữ để trong máy) | `vendor/` | ✅ |
| Dịch vụ đọc thẻ trên Pi (RC522) | `pi/reader_service.py`, `kiosk.sh`, `histobox.service` | 🟡 đã viết. ❌ chưa thử trên thiết bị thật |
| Kiểm tra gói thẻ | `tools/validate_pack.py` | ✅ |
| Thiết kế thẻ in | `tools/card-studio.html` | ✅ |
| Mô phỏng chạm thẻ | `tools/demo-cam-the.html` | ✅ |
| Canh giờ phụ đề | `tools/subtitle-timer.html` | ✅ |
| Thống kê thử nghiệm lớp 7 | `tools/stats.html` | ✅ |
| Nén mô hình | `tools/optimize-model.sh` / `.ps1` | ✅ |

---

## 5. Phần cứng

| Việc | Trạng thái |
|---|---|
| Hướng dẫn lắp ráp (tài liệu + video) | ✅ `docs/07-lap-rap-phan-cung.md`, `docs/video/` |
| Linh kiện: Pi 4, RC522, LED, còi, nút | ❓ chưa ghi nhận đã về đủ |
| Đấu dây, chạy thử Pi (T01) | ❌ |
| Kiosk 2 màn hình (T06) | ❌ |
| Hộp, mica kim tự tháp hologram | ❌ chưa ghi nhận |
| In thẻ, dán và đăng ký chip | ❌ |
| Đo tốc độ khung hình trên Pi (mô hình + video) | ❌ |

---

## 6. Tài liệu

| File | Trạng thái |
|---|---|
| `docs/01` → `docs/07` (cuộc thi, đặc tả, quyết định, kế hoạch, thuyết minh, quy trình, lắp ráp) | ✅ có |
| `docs/tai-nguyen/sa-ban-bach-dang-su-lieu.md` + sơ đồ bố cục | 🟡 chờ GV Sử duyệt |
| `docs/tai-nguyen/thap-pho-minh-su-lieu.md` | 🟡 chờ GV Sử duyệt |
| `docs/tai-nguyen/doan-mon-su-lieu.md` | 🟡 chờ GV Sử duyệt |
| `docs/tai-nguyen/lan-muong-phang-su-lieu.md`, `co-sau-chu-vang-su-lieu.md`, `canh-tay-sat-that-su-lieu.md` | 🟡 chờ GV Sử duyệt |
| Nhật ký: `AI-LOG.md`, `HANDOFF-LOG.md`, `.ai/` | ✅ cập nhật tới 14/12 |

---

## 7. Việc còn treo (xếp theo mức gấp)

1. **Thầy chốt danh sách 9 thẻ + 3 bộ ba.** Đây là việc chặn T03, việc thiết kế thẻ in và việc gắn mô hình.
2. **Linh kiện về → chạy thử Pi:** đọc thẻ, kiosk, đo tốc độ khung hình.
3. **GV Sử duyệt** lời thuyết minh, câu hỏi và 6 bảng dữ kiện (Bạch Đằng, Phổ Minh, Đoan Môn, Mường Phăng, cờ sáu chữ vàng, Sát Thát).
4. **Gắn mô hình vào thẻ** sau khi có danh sách 9 thẻ: sa bàn → TRAN-SK01, các mô hình khác tùy thẻ.
5. **In thẻ, dán chip, đăng ký UID.**
6. Làm mô hình Đền Kiếp Bạc. (Mường Phăng, cờ sáu chữ vàng, Sát Thát đã xong 13/12.)
7. Render lại video 36 giây sa bàn kiểu giống thật (đang tạm hoãn).
8. ✅ Đã gộp vào `main` và push lên GitHub (13/12, thầy duyệt).
9. Xóa file xem tạm `data/_xem-sa-ban.json` sau khi xem xong.
10. **Kiểm tra bản Web 14/12:** test Trang chủ & 3 chế độ trên GitHub Pages (`https://bancf.github.io/HistoBox/`) + điện thoại thật; quyết bản quyền nhạc nền `assets/audio/bg-home.mp3` và mẫu `chim-lac.png` trước khi nộp hồ sơ SV_STARTUP.
