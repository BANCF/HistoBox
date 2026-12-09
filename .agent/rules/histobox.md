# Quy tắc dự án HistoBox (luôn áp dụng)

Đọc `AGENTS.md` ở gốc kho trước mỗi phiên làm việc. Tóm tắt các quy tắc cứng:

- Chỉ làm việc có trong `docs/04-ke-hoach-backlog.md`. Muốn làm thêm thì ghi đề xuất (thêm gì – ở đâu – nội dung – lý do) vào `HANDOFF-LOG.md`, chờ thầy Bằng duyệt.
- Không viết, không sửa nội dung lịch sử trong `data/*.json` (narration, quiz, hotspots, sources). Chỉ tạo khung đánh dấu `TODO-HS`.
- Chạy được khi không có mạng: không CDN, thư viện chép vào `vendor/` kèm giấy phép.
- Không build step, không framework nặng. HTML + JS ES modules + Python thuần, chú thích tiếng Việt, dễ đọc cho học sinh THCS.
- Không đổi giao thức WebSocket và cấu trúc gói thẻ khi chưa cập nhật `docs/02-dac-ta-he-thong.md`.
- Tài nguyên chỉ dùng CC0, CC BY (ghi `credit`), phạm vi công cộng hoặc tự làm.
- Không thu thập dữ liệu cá nhân học sinh.
- Sau mỗi việc: ghi `HANDOFF-LOG.md` và một dòng `AI-LOG.md`.
- Ghi rõ "chưa thử trên thiết bị thật" cho mọi thứ dính tới Pi, RC522, GPIO, NFC điện thoại khi chưa thử.
- Raspberry Pi 4, RPi.GPIO kiểu BOARD; không dùng gpiozero.
- Đóng băng tính năng tối 20/12/2026. Sau đó chỉ sửa lỗi.
- Mỗi việc một nhánh git `viec/Txx-ten-ngan`. Không đẩy thẳng lên nhánh chính.
