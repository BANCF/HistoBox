# 06 – Quy trình làm việc

## 1. Ai làm gì

| Người | Việc | Quyền |
|---|---|---|
| **Thầy Bằng** (GV Tin, hướng dẫn) | Giao việc, trả lời câu hỏi mở, duyệt và gộp code, liên hệ phường, Ban giám hiệu | Quyết định cuối cùng |
| **Anti** (Antigravity) | Lập trình theo `04-ke-hoach-backlog.md`, chạy thử, ghi nhật ký | Chỉ làm việc trong backlog; việc ngoài backlog phải đề xuất |
| **Claude** | Thiết kế hệ thống, tài liệu, sơ đồ khối trên bảng trắng claude.ai, xem lại code khi thầy Bằng gửi | Tư vấn, không gộp code |
| **HS1** trưởng nhóm | Luật chơi, bàn cờ, tổ chức chơi thử, thuyết trình | |
| **HS2** nội dung | Lời thuyết minh, câu hỏi, nguồn trích dẫn, thu âm | Chỉ HS viết; GV Lịch sử duyệt |
| **HS3** phần cứng | Đấu dây, làm hộp, mica, dán và ghi chip, cùng Anti chạy T01, T06 | |
| **HS4** lập trình | Đọc hiểu code sau mỗi việc, tự làm thay đổi nhỏ, trình bày phần kỹ thuật | |
| **HS5** số liệu, kinh doanh | Khảo sát, thử nghiệm lớp 7, bảng giá thành, Canvas | |
| **GV Lịch sử** | Duyệt nội dung 14/12 và 18/12, ký xác nhận | |

**Nguồn chuẩn** là thư mục `docs/`. Sơ đồ khối trên bảng trắng claude.ai chỉ để thảo luận; khi thầy Bằng chốt điều gì trên bảng thì ghi lại vào `docs/03-quyet-dinh-va-danh-gia.md`.

## 2. Vòng làm một việc (agent)

1. **Nhận việc** – `/bat-dau-viec`: đọc `AGENTS.md`, 3 mục cuối `HANDOFF-LOG.md`, chọn việc P0 sớm nhất không bị chặn (hoặc việc thầy Bằng chỉ định). Đổi trạng thái thành "Đang làm".
2. **Lập kế hoạch ngắn**: file sẽ sửa, cách kiểm tra, rủi ro. Nếu việc đòi đổi giao thức, cấu trúc dữ liệu hoặc thêm thư viện → dừng lại, đề xuất trước.
3. **Làm** trên nhánh `viec/<Mã>-<ten-ngan>`. Code đơn giản, chú thích tiếng Việt.
4. **Chạy thử** – `/chay-thu`. Phần cứng chưa có thì ghi "chưa thử trên thiết bị thật".
5. **Cập nhật tài liệu** bị ảnh hưởng.
6. **Bàn giao** – `/ket-thuc-viec`: trạng thái "Chờ duyệt", ghi `HANDOFF-LOG.md` và `AI-LOG.md`, commit trên nhánh.
7. **Thầy Bằng duyệt**: chạy thử theo hướng dẫn trong nhật ký. Đạt → gộp vào `main`, đổi trạng thái "Xong". Chưa đạt → ghi nhận xét vào `HANDOFF-LOG.md`, agent sửa trên cùng nhánh.
8. **HS4 xem lại** phần "Giải thích cho học sinh" trong nhật ký, hỏi lại chỗ chưa hiểu.

Một việc nên xong trong 1 phiên làm việc. Việc to hơn thì tách nhỏ và ghi rõ trong backlog.

## 3. Đề xuất thay đổi ngoài backlog

Agent không tự làm. Ghi vào `HANDOFF-LOG.md`:

```
### Đề xuất – <ngày>
- Thêm gì:
- Ở đâu (file, màn hình):
- Nội dung cụ thể:
- Lý do, lợi ích cho cuộc thi:
- Tốn khoảng: <giờ>
- Ảnh hưởng tới lịch: <có/không>
```
Thầy Bằng trả lời "Duyệt" hoặc "Không" ngay dưới. Duyệt thì thêm vào backlog với mã mới rồi mới làm.

## 4. Bị chặn

Ghi trạng thái "Bị chặn" trong backlog và một dòng trong nhật ký: **cần gì, từ ai, trước ngày nào** (ví dụ: "T03 cần danh sách 9 thẻ từ thầy Bằng trước 12/12"). Chuyển sang việc khác không bị chặn.

## 5. Git

- `main`: bản đã được thầy Bằng duyệt, luôn chạy được.
- `viec/T03-goi-9-the`: mỗi việc một nhánh.
- Thông điệp commit tiếng Việt: `T03: thêm khung 9 thẻ và 3 bộ ba`.
- Gắn nhãn phiên bản khi duyệt mốc: `v0.2` (P0 xong), `v1.0-thi` (bản đóng băng 20/12).
- Không đưa lên kho: mật khẩu Wi-Fi, khóa, số liệu thử nghiệm có tên học sinh.

## 6. Cập nhật lên Raspberry Pi

```bash
cd /home/pi/histobox
git pull                           # lấy bản main mới nhất
sudo systemctl restart histobox    # khởi động lại dịch vụ đọc thẻ
# hai cửa sổ kiosk tự kết nối lại; nếu không, bấm F5 trên từng màn hình hoặc khởi động lại Pi
```
Chỉ sửa `pi/cards_map.json` thì không cần khởi động lại gì: dịch vụ đọc lại file mỗi lần cắm thẻ.

## 7. Nhịp làm việc mỗi ngày

- **Đầu phiên**: đọc 3 mục cuối `HANDOFF-LOG.md` và các trả lời của thầy Bằng.
- **Cuối phiên**: ghi nhật ký kể cả khi chưa xong (đang dở ở đâu, bước tiếp theo).
- **Từ 21/12**: chỉ sửa lỗi; mọi thay đổi phải được thầy Bằng đồng ý trước, ghi rõ lỗi gì, sửa ở đâu.

## 8. Kiểm tra trước buổi thử nghiệm (20/12)

- [ ] Bật nguồn Pi, sau ≤ 60 giây hai màn hình đúng chế độ, có tiếng.
- [ ] 9 thẻ thật đều đọc được, không trùng UID; rút thẻ về màn chờ.
- [ ] Mọi thẻ có file thu âm, phụ đề đúng câu, câu hỏi đã được GV Lịch sử duyệt.
- [ ] 3 bộ ba đều kích hoạt đúng.
- [ ] Hologram vừa kim tự tháp, có mái che, nhìn rõ trong phòng sáng.
- [ ] Điện thoại Android và iPhone: chạm thẻ hoặc quét QR mở đúng trang, nút "Xem hologram" có tiếng.
- [ ] Xuất CSV số liệu mở được bằng Excel.
- [ ] Laptop dự phòng chạy chế độ giả lập, đã thử.
- [ ] `AI-LOG.md` đầy đủ để đưa vào bảng kê khai.
