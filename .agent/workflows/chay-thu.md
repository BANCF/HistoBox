---
description: Chạy thử toàn bộ HistoBox trên máy tính trước khi báo xong
---
1. Chạy `python3 -m http.server 8000` ở gốc kho.
2. Mở `http://localhost:8000/?ws=off`, bấm "Bấm để bắt đầu", mở bảng "Giả lập":
   - Cắm lần lượt 3 thẻ → phải hiện mô hình, thông tin, phụ đề chạy, sau đó ra câu hỏi.
   - Trả lời bằng phím 1/2/3 → điểm đội tăng khi đúng.
   - Cắm đủ 3 thẻ của một bộ ba → hiện "BỘ BA LỊCH SỬ!".
   - Rút thẻ → về màn chờ, chuyển lượt đội.
3. Mở `http://localhost:8000/?id=TRAN-NV01` ở khung điện thoại (DevTools, 390×844): nút "Nghe thuyết minh" và "Xem hologram" chạy được.
4. Mở `http://localhost:8000/?mode=holo&ws=off&id=TRAN-SK01`: 4 góc nhìn, chân mô hình hướng vào tâm, không lấn sang ô bên cạnh.
5. Chạy `python3 pi/reader_service.py --mock`, mở `?mode=screen&autostart=1` và `?mode=holo`, gõ `i TRAN-NV01`, `a 1`, `r`: hai cửa sổ cùng đổi, dịch vụ in lệnh đèn/còi.
6. Mở DevTools Console ở cả 3 chế độ: không có lỗi đỏ (trừ lỗi tải phông chữ khi không có mạng).
7. Nếu có `tools/validate_pack.py`: chạy với mọi file trong `data/`, phải báo "OK".
8. Ghi kết quả từng bước vào mục của việc này trong `HANDOFF-LOG.md`.
