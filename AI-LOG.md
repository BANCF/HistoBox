# Nhật ký sử dụng AI (để kê khai trong hồ sơ dự thi – Thể lệ mục II.2.e)

Mỗi lần dùng AI ghi một dòng. Học sinh tự dùng AI cũng ghi vào đây.

| Ngày | Công cụ | Mục đích | Phạm vi (file, nội dung) | Người kiểm tra lại |
|---|---|---|---|---|
| 08/12/2026 | Claude (Anthropic) | Gợi ý ý tưởng, nghiên cứu thể lệ, tìm nguồn 3D/2D | Danh mục nguồn `docs/tai-nguyen/`, đánh giá khả thi | Thầy Bằng |
| 09/12/2026 | Claude (Anthropic) | Thiết kế hệ thống, viết khung mã nguồn v0.1 | `index.html`, `css/`, `js/`, `pi/`, `docs/` | Thầy Bằng, HS4 |
| 09/12/2026 | Claude (Anthropic) | Soạn 3 thẻ nội dung MẪU để chạy thử | `data/tran.json` (sẽ được HS viết lại, GV Lịch sử duyệt) | GV Lịch sử |
| 09/12/2026 | Antigravity (Google) | Viết công cụ kiểm tra gói thẻ JSON (T02) | `tools/validate_pack.py`, `tools/README.md` | Thầy Bằng, HS4 |
| 09/12/2026 | Antigravity (Google Gemini) | Viết công cụ canh giờ phụ đề chạy không mạng (T05) và cập nhật hướng dẫn | `tools/subtitle-timer.html`, `tools/README.md`, `docs/04-ke-hoach-backlog.md`, `HANDOFF-LOG.md` | Thầy Bằng, HS4 |
| 09/12/2026 | Antigravity (Google) | Triển khai T07: thêm cột mã buổi/nhóm vào logger CSV và tạo trang thống kê không cần mạng | `js/logger.js`, `js/app.js`, `index.html`, `css/app.css`, `tools/stats.html`, `tools/README.md`, `docs/02-dac-ta-he-thong.md` | Thầy Bằng, HS4, HS5 |
| 09/12/2026 | Antigravity (Google) | Triển khai T11: tải phông Be Vietnam Pro (WOFF2, SIL OFL 1.1) chạy không mạng, bỏ liên kết Google Fonts và kiểm thử offline | `vendor/fonts/*`, `index.html`, `README.md`, `docs/04-ke-hoach-backlog.md`, `HANDOFF-LOG.md` | Thầy Bằng, HS4 |
| 09/12/2026 | Claude (Anthropic) + Antigravity (Google) | Triển khai T04: script tối ưu mô hình 3D (Meshopt), hỗ trợ `holo_scale`, kiểm thử Playwright 3 chế độ và cập nhật tài liệu | `tools/optimize-model.sh`, `tools/optimize-model.ps1`, `vendor/three/addons/libs/*`, `js/scene.js`, `tools/validate_pack.py`, `docs/02-dac-ta-he-thong.md`, `docs/04-ke-hoach-backlog.md`, `README.md`, `tools/README.md`, `HANDOFF-LOG.md` | Thầy Bằng, HS4 |
