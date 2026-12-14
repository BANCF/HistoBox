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
