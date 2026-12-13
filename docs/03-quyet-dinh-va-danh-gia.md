# 03 – Quyết định đã chốt, câu hỏi còn mở, đánh giá khả thi

## Quyết định đã chốt (thầy Bằng, 08–09/12/2026)
| # | Quyết định |
|---|---|
| D1 | Sản phẩm dự thi: **HistoBox** – thẻ lịch sử gắn chip NFC + trạm đọc thẻ + Web App. |
| D2 | Trạm dùng **Raspberry Pi 4** tự chạy, không cần laptop (thay cho phương án ESP32 + laptop). |
| D3 | Nội dung hiện dưới dạng **hologram mô phỏng** (ảo ảnh Pepper's ghost) bằng **kim tự tháp mica** trên màn hình nằm ngửa. Màn hình: mượn màn máy tính cũ 19–22 inch ở phòng máy. |
| D4 | Người xem dùng **điện thoại của chính mình**, chạm NFC hoặc quét QR, **không cài gì**. |
| D5 | Pi xuất 2 màn hình: HDMI 0 hologram, HDMI 1 máy chiếu (phụ đề, câu hỏi, điểm). |
| D6 | Thẻ **NFC NTAG215 phôi nhựa PVC** trắng mua sẵn (cỡ thẻ ATM 54 × 85,6 mm, dùng dọc); in **decal** 2 mặt dán lên phôi; **mã QR ở mặt trước** như thiết kế gốc, mặt sau đồng nhất; ghi URL và khóa chip bằng app **NFC Tools**. *(11–12/12: đổi từ sticker NTAG213 dán thẻ giấy 63 × 88 mm, cho thẻ cứng cáp. Quy chuẩn: `docs/02` mục 4b.)* |
| D7 | Đăng ký tên dự án **18/12**, nộp hồ sơ **25/12**. |
| D8 | Lĩnh vực dự thi: Giáo dục, văn hóa, du lịch, tài chính và dịch vụ. |

## Câu hỏi còn mở (đang làm theo phương án gợi ý cho tới khi thầy Bằng trả lời)
| # | Câu hỏi | Phương án đang theo |
|---|---|---|
| Q1 | Raspberry Pi 4 hay Pi 5? | Pi 4 (4 GB): có jack âm thanh 3,5 mm và 2 cổng HDMI, rẻ hơn |
| Q2 | Làm mấy trạm cho bản thi? | 1 hộp Pi; dự phòng bằng laptop chạy chế độ giả lập |
| Q3 | Gói thẻ đầu tiên bao nhiêu thẻ? | 9 thẻ (3 bộ ba) + 3 thẻ dự phòng; 12 thẻ để vòng sau |
| Q4 | Web App đặt ở đâu? | GitHub Pages cho điện thoại; trên Pi phục vụ tại chỗ, không cần mạng |
| Q5 | Trên lớp trình chiếu bằng gì? | Cổng HDMI thứ hai của Pi ra máy chiếu có sẵn |
| Q6 | Giáo viên Lịch sử nào duyệt nội dung? | Chưa có tên |
| Q7 | Cắt khỏi bản thi: AR, phụ đề chạy từng chữ? | Đồng ý cắt; luật "Dòng thời gian" làm nếu kịp trước 18/12 |
| Q8 | Ghi chip bằng NFC Tools thay cho Xưởng thẻ trên trạm? | Đồng ý cho bản thi |
| Q9 | Ngày thử nghiệm với lớp 7? | Thứ Hai 21/12 và thứ Ba 22/12 |
| Q10 | Thêm 3 nút A, B, C trên hộp (đã có trong code)? | Chờ duyệt để thêm vào bảng linh kiện |
| Q11 | Mẫu đăng ký của phường hỏi căn cước và số tài khoản học sinh, trong khi Thể lệ không cho thu ở giai đoạn đăng ký | Hỏi lại phường trước khi điền |

## Đánh giá khả thi (09/12/2026)
**Kết luận: khả thi**, đủ làm bản mẫu chạy thật trước 25/12 nếu cắt AR và phụ đề chạy từng chữ, giảm còn 9 thẻ. Dùng Raspberry Pi bỏ được laptop và Wi-Fi/MQTT nhưng thêm 2–3 ngày cài đặt. Rủi ro lớn nhất là **khối lượng nội dung và lịch duyệt của giáo viên Lịch sử**, không phải công nghệ.

| Thành phần | Khả thi | Rủi ro chính | Chỉnh cho bản thi 25/12 |
|---|---|---|---|
| Thẻ NFC, in thẻ | Cao | chờ hàng 2–4 ngày | đặt mua ngay hôm nay, dư 30% chip |
| Ghi chip | Cao | — | ghi và khóa bằng app NFC Tools trên điện thoại |
| Hộp Raspberry Pi 4 | Vừa | cài hệ điều hành, kiosk 2 màn hình mất 2–3 ngày | làm theo hướng dẫn kiosk có sẵn; dự phòng: laptop chạy chế độ giả lập |
| Đọc thẻ trên Pi | Cao | RC522 phải cấp 3,3 V, phải bật SPI | dùng thư viện mfrc522 có sẵn, gửi mã thẻ qua WebSocket |
| Hologram kim tự tháp | Vừa | gian hàng sáng làm ảnh mờ | màn hình sáng tối đa, mái che đen, ảnh lật gương |
| Điện thoại người xem | Cao | trình duyệt chặn tự phát tiếng, màn hình tự tắt | nút "Xem hologram" bật tiếng; giữ màn sáng bằng Wake Lock; in QR cho máy không có NFC |
| Ảnh + giọng đọc | Cao | thu âm nhiều đoạn tốn buổi | thu dồn 1 buổi, mỗi đoạn 30–45 giây |
| Phụ đề theo lời đọc | Vừa | phải canh giờ từng câu | hiện từng câu theo mốc giây ghi tay |
| Mô hình 3D | Vừa | thời Trần ít mô hình; Pi yếu với mô hình nặng | giảm dưới 50 nghìn mặt; thẻ thiếu 3D dùng ảnh |
| AR trên điện thoại | Thấp | tốn thời gian thử nhiều máy | cắt khỏi bản thi |
| Trắc nghiệm + Bộ ba | Cao | — | giữ nguyên, đây là điểm khác biệt |
| Dòng thời gian | Vừa | thêm luật, thêm lượt thử | chỉ làm nếu xong phần lõi trước 18/12 |
| Nội dung + GV duyệt | Thấp | khối lượng lớn nhất, phụ thuộc lịch GV | giảm còn 9 thẻ (3 bộ ba), duyệt 2 đợt: 14/12 và 18/12 |
| Thử nghiệm lớp 7 | Vừa | cần xin tiết, xin phép phụ huynh | đăng ký với Ban giám hiệu ngay tuần này |
| HS làm chủ phần lõi | Vừa | giám khảo hỏi từng em | mỗi em giữ nhật ký phần việc, tập trả lời 2 buổi |

## Nội dung lịch sử cần lưu ý khi học sinh viết (đã kiểm tra 08/12)
- **Khuê Văn Các** (dựng năm 1805, thời Nguyễn) không thuộc gói thời Trần → để gói "Thăng Long – Hà Nội". Mô tả đúng: lầu vuông 2 tầng, 8 mái lợp ngói, tầng dưới 4 trụ gạch vuông, tầng trên bằng gỗ có cửa tròn; "sơn son thếp vàng" là tấm biển, không phải cả mái.
- **Năm sinh Trần Hưng Đạo** các nguồn ghi khác nhau → ghi "? – 1300" hoặc ghi rõ theo nguồn nào.
- Mô hình 3D do AI tạo dễ sai giáp trụ, thuyền, kiến trúc → giáo viên Lịch sử xem trước, gắn nhãn `minh_hoa`.
- Gói mở rộng gợi ý cho vòng sau: "Di sản Nghĩa Đô" (nghề giấy sắc phong của dòng họ Lại).
