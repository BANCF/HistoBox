# Nhật ký bàn giao

Mỗi việc một mục, mục mới nhất ở cuối. Mẫu:

```
## <ngày> · <Mã việc> · <tên việc> · <người/agent>
- Trạng thái: Chờ duyệt | Đang dở | Bị chặn
- Đã làm:
- File đã sửa:
- Cách kiểm tra (thầy Bằng làm theo):
- Chưa thử trên thiết bị thật:
- Giải thích cho học sinh (3–5 câu, để HS4 hiểu và trình bày):
- Việc tiếp theo / cần ai làm gì:
- Nhận xét của thầy Bằng:
```

---

## 09/12/2026 · Khởi tạo · Bàn giao từ Claude sang Anti · Claude
- Trạng thái: Chờ duyệt
- Đã làm: thiết kế hệ thống (Pi, hologram kim tự tháp, điện thoại không cài gì); Web App v0.1 ba chế độ; dịch vụ Pi `pi/reader_service.py`; systemd, kiosk; gói 3 thẻ mẫu; tài liệu `docs/01–06`; danh mục 113 nguồn 3D/2D miễn phí.
- Cách kiểm tra: làm theo `.agent/workflows/chay-thu.md`.
- Đã thử: toàn bộ luồng trên máy tính (Chromium) và với trạm giả lập `--mock`: cắm thẻ, trả lời bằng nút B, rút thẻ, lệnh đèn/còi, cửa sổ hologram đồng bộ.
- Chưa thử trên thiết bị thật: RC522, GPIO, kiosk 2 màn hình, Web NFC trên Android, iPhone.
- Giải thích cho học sinh: Hộp HistoBox có một máy tính nhỏ Raspberry Pi. Chương trình Python trên Pi đọc mã chip trong thẻ, tra bảng để biết đó là thẻ nào, rồi báo cho trang web đang mở trên 2 màn hình qua WebSocket. Trang web vẽ mô hình 3D bằng thư viện Three.js; ở chế độ hologram nó vẽ 4 góc nhìn quanh tâm, lật gương, để khi đặt kim tự tháp mica lên, mỗi mặt phản chiếu một góc và ta thấy vật thể lơ lửng. Thuyết minh đọc từng câu và hiện phụ đề; hết thì ra câu hỏi, trả lời đúng được cộng điểm, đủ 3 thẻ liên quan được thưởng "Bộ ba lịch sử".
- Việc tiếp theo: P0 trong `docs/04-ke-hoach-backlog.md`. T03 chờ thầy Bằng gửi danh sách 9 thẻ. T01, T06 chờ linh kiện.
- Nhận xét của thầy Bằng:
