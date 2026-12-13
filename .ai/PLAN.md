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
