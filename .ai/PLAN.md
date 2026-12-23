# Kế hoạch: Sa bàn Bạch Đằng 1288 – hướng C (video dựng sẵn + mô hình xoay được)

Thầy Bằng duyệt hướng C ngày 13/12/2026. Mọi bố cục phải bám sử liệu (xem `docs/tai-nguyen/sa-ban-bach-dang-su-lieu.md`), GV Sử duyệt sơ đồ.

- [x] Thu thập nguồn: 4 bài (Wikipedia, BTLSQG, BQL Vịnh Hạ Long, Znews), bản đồ trận đánh Wikimedia (CC BY 3.0, Lưu Ly), dữ liệu sông OSM (ODbL) [owner: claude]
- [x] Bảng dữ kiện có trích nguồn + sơ đồ bố cục nhìn từ trên (để GV Sử duyệt) [owner: claude] [files: docs/tai-nguyen/sa-ban-bach-dang-su-lieu.md, docs/tai-nguyen/sa-ban-bach-dang-bo-cuc.png] 
- [x] Trích địa hình thật từ OSM → mặt nạ sông + điểm mốc [owner: claude] [files: tools/blender/lay_dia_hinh_bach_dang.py, tools/blender/du-lieu/*]
- [x] Cảnh Blender v2 dùng chung cho video và mô hình nhẹ [owner: claude] [files: tools/blender/sa_ban_bach_dang.py]
- [ ] Render video (TẠM HOÃN theo lời thầy 13/12) 30–40 giây nền đen cho hologram [owner: claude] [files: assets/video/TRAN-SK01-*.mp4]
- [x] Web App: trường `holo_video` – phát video trong 4 ô hologram + màn chiếu/điện thoại, hết video chuyển sang mô hình [owner: claude] [files: js/scene.js, js/app.js, docs/02, tools/validate_pack.py]
- [x] Xuất mô hình nhẹ xoay được (< 2 MB, < 50k tam giác) [owner: claude]
- [ ] Kiểm thử Playwright, ghi HANDOFF/AI-LOG; chờ thầy duyệt rồi mới gắn vào TRAN-SK01 [owner: claude]
- [ ] GV Sử duyệt bảng dữ kiện + sơ đồ; sửa theo ý kiến [owner: thầy Bằng / GV Sử]
- [ ] Đo trên Pi 4: video 720×720 có mượt không, FPS mô hình nhẹ [owner: thầy Bằng]

# Kế hoạch 15/12/2026: hoàn thiện trang chủ trước hạn đóng băng 20/12

Antigravity có token lại (thầy Bằng báo 15/12). Claude lập kế hoạch và review; agy làm giao diện. Không giao agy `git push` hay xóa file.

- [x] G1. Trưng bày 3D: thêm tab cho TRAN-DT02, TRAN-DT03, TL-DD01, DS-DT01, DB-DD01, HCM-NV01 (dữ liệu đọc từ 5 gói trong `DEFAULT_PACKS`), hàng tab thành lưới gọn; khung 3D chỉ phóng to khi giữ Ctrl hoặc sau khi bấm vào khung, không chặn cuộn trang [owner: agy] [files: index.html, js/home.js, css/home.css]
- [x] G2. Chim Lạc không bay đè lên chữ và khung 3D (xuống dưới lớp nội dung, bớt số con, mục nền kem đổi màu đồng sẫm hoặc bỏ) [owner: agy] [files: js/home.js, css/home.css]
- [x] G3. Nút nhạc góc trái dưới thu gọn, không che chân trang và nội dung trên điện thoại [owner: agy] [files: css/home.css, js/home.js]
- [x] G4. Điện thoại: thêm nút menu ☰ cho thanh điều hướng; dòng nhãn "SV_STARTUP IX…" không gãy 2 dòng [owner: agy] [files: index.html, css/home.css, js/home.js]
- [x] G5. Nhẹ trang: bản WebP cho `assets/img/cards/back.png`, `VL-NV01.png`, `assets/img/art/trong-dong-dong-son.png` dùng trên trang chủ (giữ file PNG gốc) [owner: agy] [files: assets/img/..., index.html, js/home.js]
- [x] R1. Review diff của agy, chụp kiểm 1366/390 px, commit khi thầy cho phép [owner: claude]
- [ ] T1. Ghi địa chỉ vào chip NFC 8 thẻ, đăng ký UID vào `pi/cards_map.json`, in thẻ từ `thiet-ke/the-moi/the-chuan-ntag215/` [owner: thầy Bằng]
- [ ] T2. GV Sử duyệt nội dung 8 thẻ (18/12); học sinh viết thuyết minh, câu hỏi thay TODO-HS [owner: thầy Bằng / HS]

# Kế hoạch 23/12/2026: thêm mô hình của thầy đồng hành (Lê Lợi, sa bàn Chi Lăng) + 2 thẻ mới

Nguồn: `../../bosung/` (ngoài repo, chỉ đọc, KHÔNG sửa/xóa). Claude đã review 23/12: cả hai trang chạy offline, 0 lỗi console, không gọi mạng.
- Ảnh thẻ: `../../bosung/Gemini_Generated_Image_e31b807cae02d393.png` (1402×1079) chứa 2 thẻ cạnh nhau: trái Lê Lợi, phải Trận Chi Lăng. QR trên ảnh là QR giả do AI vẽ, phải thay bằng QR thật. Mã in góc dưới phải "HL-001"/"HL-002" phải đổi thành mã chuẩn.
- Mô hình Lê Thái Tổ: gốc `../../bosung/Gửi web/le_thai_to_gui_web/ban_goc/le_thai_to_v12_fixed.glb` (37 MB). Bản web của thầy nén Draco, Web App KHÔNG hỗ trợ Draco → tối ưu lại từ file gốc bằng `tools/optimize-model.sh` (Meshopt).
- Sa bàn Chi Lăng: trang three.js độc lập `../../bosung/Gửi web/{index.html,dia-hinh.js,do-hoa.js,three.min.js}` (~9 MB), không phải .glb.
- Mã thẻ mới: gói `HL` (Khởi nghĩa Lam Sơn – Hậu Lê): `HL-NV01` Lê Lợi, `HL-SK01` Trận Chi Lăng. QR: `https://bancf.github.io/HistoBox/?id=HL-NV01` / `...?id=HL-SK01`.
- Ghi công: chưa biết tên thầy → ghi "thầy giáo đồng hành của đội HistoBox (tự dựng)"; Claude sẽ hỏi thầy Bằng tên để điền sau.

- [x] A1. Tài nguyên [owner: agy] [files: trung-bay/chi-lang/*, assets/models/HL-NV01.glb, assets/models/nguon/le-thai-to-goc.glb, assets/img/cards/HL-NV01.webp, assets/img/cards/HL-SK01.webp, assets/img/art/HL-SK01.webp, ../../thiet-ke/the-moi/the-chuan-ntag215/HL-*]
  1. Sao chép 4 file sa bàn vào `trung-bay/chi-lang/` (giữ nguyên nội dung), chỉ thêm vào index.html: một nút nhỏ "← Về HistoBox" (href `../../index.html#phong-3d`) không che giao diện sẵn có, và một dòng ghi công nhỏ "Sa bàn do thầy giáo đồng hành của đội HistoBox dựng · three.js (MIT)". Thêm `trung-bay/chi-lang/GHI-CHU.md`: tác giả, ngày nhận 23/12/2026, nguồn dữ kiện ("theo lược đồ và bài viết của Bảo tàng Lịch sử" như trang ghi), giấy phép three.js MIT, dung lượng, "chưa thử trên Pi 4".
  2. Chép file gốc Lê Thái Tổ thành `assets/models/nguon/le-thai-to-goc.glb` (đã bị .gitignore, đúng ý), chạy `bash tools/optimize-model.sh assets/models/nguon/le-thai-to-goc.glb assets/models/HL-NV01.glb` → phải < 2 MB, < 50k tam giác, không Draco. Nếu mặt/kiếm vỡ hình rõ rệt thì thử tham số tam giác lớn hơn trong giới hạn 50k.
  3. Ảnh thẻ: cắt 2 thẻ khỏi ảnh Gemini (bỏ nền đen/trắng ngoài góc bo, tô góc bằng màu viền đỏ), co về đúng 626×999 px (thành phẩm 53×84,6 mm; cho phép lệch tỉ lệ ≤ 3,5%, KHÔNG cắt mất viền hoa văn, KHÔNG sửa tranh/chữ khác). Xóa QR giả (tô màu nền giấy lấy mẫu ngay cạnh), vẽ QR thật bằng `vendor/qrcode/qrcode-gen.js` (`HistoQR.encode(url,'M')`, `drawToCanvas(..., {quiet:0, fg:'#1c140e', bg:'transparent'})`), cạnh QR = số nguyên px mỗi mô-đun, to nhất vừa vùng QR cũ (mục tiêu ≥ 3 px/mô-đun), giữ lề nền giấy ≥ 1,5 mm (~18 px) quanh QR. Thay chữ "HL-001"/"HL-002" bằng "HL-NV01"/"HL-SK01" cùng vị trí, màu đỏ sẫm, phông có chân. Xuất:
     - web: `assets/img/cards/HL-NV01.webp`, `HL-SK01.webp` (626×999, chất lượng ~90)
     - in: `../../thiet-ke/the-moi/the-chuan-ntag215/HL-NV01_thanh-pham-53x84.6mm.png` (626×999) và `HL-NV01_decal-56x87.6mm.png` (662×1035: thành phẩm đặt giữa, 18 px tràn lề mỗi cạnh bằng cách kéo dãn pixel mép); tương tự HL-SK01.
     - `assets/img/art/HL-SK01.webp`: tranh minh họa giữa thẻ Chi Lăng (chỉ phần tranh trong khung) để làm ảnh hologram.
     Dùng Python Playwright (đã cài) + canvas, máy không có PIL. Script để trong `tools/` không cần; để trong thư mục tạm.
- [x] A2. Dữ liệu + giao diện [owner: agy] [files: data/hau-le.json, js/app.js, js/home.js, index.html, css/home.css, tools/validate_pack.py, docs/02-dac-ta-he-thong.md, app/màn xem thẻ (file HTML của Web App)]
  1. `data/hau-le.json`: gói `HL`, title "Khởi nghĩa Lam Sơn – nhà Hậu Lê", `sample: true`, note TODO-HS như các gói khác. 2 thẻ theo đúng mẫu `data/ho-chi-minh.json`: HL-NV01 (type NV, title "Lê Lợi", subtitle "Nhân vật · Lê Thái Tổ", century "XV", years "1385–1433", model `assets/models/HL-NV01.glb`, card_image webp, trust "minh_hoa", credit "Lê Thái Tổ – mô hình 3D do thầy giáo đồng hành của đội HistoBox tự dựng (Blender)"), HL-SK01 (type SK, title "Trận Chi Lăng", subtitle "Sự kiện · Ải Chi Lăng", century "XV", years "1427", không có model, placeholder "stakes", `art_image`/`holo_image` = `assets/img/art/HL-SK01.webp`, trường mới `scene_page: "trung-bay/chi-lang/index.html"`, credit "Sa bàn 3D Chi Lăng – Xương Giang do thầy giáo đồng hành của đội HistoBox dựng (three.js), theo lược đồ của Bảo tàng Lịch sử"). narration/quiz/sources để TODO-HS (KHÔNG tự viết nội dung lịch sử).
  2. Thêm `'data/hau-le.json'` vào `DEFAULT_PACKS` (js/app.js) và `GALLERY_PACKS` (js/home.js).
  3. Web App (`?id=`): nếu thẻ có `scene_page` thì hiện nút "Mở sa bàn 3D tương tác" mở trang đó (cùng tab, có đường quay lại).
  4. Trang chủ, mục Bộ thẻ di sản (`#bo-the`): thêm 2 thẻ lật (mặt trước webp mới, mặt sau back.webp) cùng kiểu 8 thẻ cũ; lưới 10 thẻ phải cân (ví dụ 5×2 trên máy tính), không vỡ ở 390 px.
  5. Trang chủ, Phòng trưng bày 3D: thêm tab "Lê Lợi" (HL-NV01, xoay mô hình như tab khác, có dữ liệu dự phòng trong `items`) và "Sa bàn Chi Lăng" (HL-SK01): khi chọn tab này thì ẩn canvas, hiện `<iframe>` trang sa bàn trong khung (chỉ gán src lần đầu chọn để không tải 9 MB sớm) + nút "Mở toàn màn hình"; rời tab thì gỡ/ẩn iframe và hiện lại canvas. Dòng "Nguồn mô hình" hiện credit.
  6. `tools/validate_pack.py`: chấp nhận `scene_page` (tùy chọn, phải là đường dẫn tệp tồn tại, dùng `kiem_tra_duong_dan_tep`). docs/02: thêm gói HL vào danh sách gói chính thức (dòng 89) và mô tả trường `scene_page`.
- [x] R2. Claude review diff (23/12: đạt, chờ thầy cho commit), kiểm QR, validate_pack, Playwright 1366/390, báo thầy; commit/push khi thầy cho phép [owner: claude]
- [ ] T3. Thầy Bằng: cho biết tên thầy đồng hành để ghi công; GV Sử duyệt 2 thẻ; in + ghi chip NFC HL-NV01/HL-SK01 [owner: thầy Bằng]

# Kế hoạch 23/12/2026 (tối): soạn nháp thuyết minh, câu hỏi, nguồn cho 8 thẻ còn TODO-HS

Thầy Bằng (người duyệt dự án) yêu cầu trực tiếp ngày 23/12/2026: cho AI soạn nháp `narration`, `quiz`, `sources`, `hotspots`, `related` cho các thẻ còn TODO-HS. Đây là NGOẠI LỆ có chủ ý đối với quy tắc 2 của AGENTS.md. Nội dung là BẢN NHÁP chờ GV Lịch sử duyệt: giữ `"sample": true`, `"reviewed_by": ""`; sửa `note` của gói thành: "Nội dung do AI (Antigravity/Gemini) soạn nháp 23/12/2026 theo yêu cầu thầy Bằng, Claude rà soát. GV Lịch sử cần duyệt trước khi dùng chính thức."

Mẫu chuẩn: thẻ `TRAN-NV01` trong `data/tran.json` (đọc trước để theo đúng giọng văn và cấu trúc). Quy cách mỗi thẻ:
- `narration`: 4–5 câu, mỗi câu 1 ý, ≤ 30 chữ, lời văn dễ hiểu cho học sinh lớp 7 (đọc to thành tiếng, phụ đề từng câu). Chỉ dùng sự kiện, năm, tên người, địa danh chắc chắn đúng theo SGK Lịch sử và Địa lí (CT GDPT 2018) và nguồn chính thống; truyền thuyết phải nói rõ là "tương truyền". Không phóng đại, không bịa số liệu. Câu nào không chắc thì bỏ.
- `hotspots`: 2 mục `{label, at}`, `at` = chỉ số câu (từ 0) trong narration.
- `quiz`: 2 câu, mỗi câu 3 lựa chọn, đúng 1 đáp án, `answer` là chỉ số (0–2), đáp án đúng KHÔNG cùng vị trí ở cả hai câu; phương án nhiễu hợp lý nhưng sai rõ ràng; câu trả lời phải nằm trong narration; tránh hỏi đúng điều đã in trên mặt thẻ (`teaser`, nếu có).
- `related`: các card_id liên quan có sẵn trong các gói `data/*.json` (chỉ dùng mã có thật).
- `sources`: 2–3 nguồn có thật, kiểm được: SGK Lịch sử và Địa lí lớp 6/7/9 (ghi tên chủ đề/bài, không đoán số bài nếu không chắc), trang chính thức (Bảo tàng Lịch sử quốc gia baotanglichsu.vn, Trung tâm Bảo tồn Di sản Thăng Long hoangthanhthanglong.vn, Cổng TTĐT tỉnh…), Wikipedia tiếng Việt (ghi đúng tên bài). Dùng Google kiểm từng URL còn sống và từng sự kiện trước khi ghi. KHÔNG bịa URL.
- Không sửa trường khác (model, credit, card_image, teaser…). JSON giữ định dạng thụt 2 dấu cách như hiện tại, UTF-8.
- Tự kiểm: `python tools/validate_pack.py <file>` (KHÔNG dùng --allow-todo) phải OK; `grep -c TODO <file>` = 0.

- [x] B1. TRAN-DT02 (Lá cờ thêu sáu chữ vàng), TRAN-DT03 (Tháp Phổ Minh), TL-DD01 (Đoan Môn), DS-DT01 (Trống đồng Đông Sơn) [owner: agy] [files: data/tran.json (chỉ 2 thẻ này + note), data/thang-long.json, data/dong-son.json]
- [x] B2. DB-DD01 (Lán Mường Phăng), HCM-NV01 (Chủ tịch Hồ Chí Minh), HL-NV01 (Lê Lợi), HL-SK01 (Trận Chi Lăng) [owner: agy] [files: data/dien-bien-phu.json, data/ho-chi-minh.json, data/hau-le.json]
- [x] R3. Claude rà từng câu sử liệu, kiểm nguồn, validate, rồi commit + push (thầy đã cho phép 23/12) [owner: claude]
