# Kịch bản video "Lắp ráp Hộp HistoBox"

Video hoạt hình, **không có giọng đọc, chỉ phụ đề** (học sinh có thể tự thu giọng sau). Khung 1920×1080, nền tối xanh đen giống giao diện HistoBox, phông Be Vietnam Pro (`vendor/fonts/`). Nội dung bám đúng `docs/07-lap-rap-phan-cung.md`; nếu sửa sơ đồ chân thì sửa cả hai.

Quy ước: mỗi cảnh có **thời lượng**, **hình** (cái gì xuất hiện, chuyển động ra sao) và **phụ đề** (hiện ở dải dưới màn hình; cảnh dài có nhiều dòng phụ đề nối tiếp, mỗi dòng ghi giây bắt đầu tính từ đầu cảnh). Góc trên phải luôn hiện "Bước x/6" khi đang ở một bước lắp.

Màu dây: đỏ = nguồn (3,3 V hoặc 5 V), đen = GND, các màu khác = tín hiệu (vàng, xanh lá, xanh dương, cam, tím, trắng).

---

## Cảnh 1 · Mở đầu · 6 giây
- Hình: chữ lớn "HistoBox" + dòng "Hướng dẫn lắp ráp phần cứng" hiện mờ dần; phía dưới hình kim tự tháp mica nhỏ phát sáng nhẹ.
- Phụ đề (0 s): "Video này hướng dẫn lắp Hộp HistoBox từng bước. Lắp xong phần nào, thử ngay phần đó."

## Cảnh 2 · An toàn · 16 giây
- Hình: 3 thẻ cảnh báo màu cam lần lượt bật lên, mỗi thẻ một biểu tượng: phích cắm gạch chéo; "3,3 V" chữ to với dấu tích, "5 V" gạch chéo trên RC522; chân GPIO với tia sét gạch chéo.
- Phụ đề:
  - 0 s: "Quy tắc 1: rút nguồn Pi trước khi cắm hoặc rút bất kỳ dây nào."
  - 5 s: "Quy tắc 2: đầu đọc RC522 chỉ dùng 3,3 V, cắm 5 V là hỏng."
  - 10 s: "Quy tắc 3: không bao giờ nối chân 5 V vào chân GPIO. Dò dây hai lần trước khi cắm điện."

## Cảnh 3 · Linh kiện · 14 giây
- Hình: lưới các hình vẽ đơn giản xuất hiện lần lượt, mỗi hình có nhãn: Raspberry Pi 4, nguồn USB-C 5 V 3 A, thẻ nhớ, RC522, chip NTAG213, LED RGB + 3 điện trở 220 Ω, còi chủ động, transistor S8050 + điện trở 1 kΩ, 3 nút nhấn, 4 tấm mica, loa mini, 2 cáp micro-HDMI.
- Phụ đề:
  - 0 s: "Chuẩn bị linh kiện theo danh sách trong file docs/07."
  - 7 s: "Lưu ý: mua RC522 loại 13,56 MHz, còi loại chủ động, và thêm một điện trở 1 kΩ cho transistor."

## Cảnh 4 · Tìm chân số 1 · 14 giây
- Hình: bo mạch Raspberry Pi nhìn từ trên, hàng 40 chân ở mép trên, cổng USB/LAN bên phải. Phóng to vào hàng chân: chân lẻ hàng dưới, chân chẵn hàng trên; chân 1 (góc trái hàng dưới, ô vuông) nhấp nháy vàng, có mũi tên chỉ "Chân 1". Các chân GND tô đen, 3,3 V tô cam, 5 V tô đỏ.
- Phụ đề:
  - 0 s: "Cầm Pi sao cho hàng chân ở mép trên, cổng USB quay sang phải."
  - 6 s: "Chân 1 ở góc trái hàng dưới. Hàng dưới là chân lẻ, hàng trên là chân chẵn."

## Cảnh 5 · Bước 1/6 – Cài thẻ nhớ, bật SPI · 14 giây
- Hình: bên trái biểu tượng thẻ nhớ cắm vào Pi; bên phải một cửa sổ terminal, chữ gõ dần: `sudo raspi-config` → menu "Interface Options › SPI › Yes" sáng lên → dòng `ls /dev/spidev*` → in ra `/dev/spidev0.0` màu xanh.
- Phụ đề:
  - 0 s: "Cài Raspberry Pi OS 64-bit, tên người dùng pi."
  - 5 s: "Chạy raspi-config, bật SPI và chọn giao diện X11, rồi khởi động lại."
  - 10 s: "Thấy /dev/spidev0.0 là đã bật SPI thành công."

## Cảnh 6 · Bước 2/6 – Nối đầu đọc RC522 · 36 giây
- Hình: bên trái hàng chân Pi (như cảnh 4), bên phải module RC522 với 8 chân nhãn rõ: SDA, SCK, MOSI, MISO, IRQ, GND, RST, 3.3V. Từng dây được vẽ ra (đường cong mềm, chạy dần từ chân RC522 tới chân Pi), mỗi dây 4 giây, đồng thời một bảng nhỏ ở góc dưới phải tích dòng tương ứng:
  1. SDA → 24 (vàng)
  2. SCK → 23 (xanh lá)
  3. MOSI → 19 (xanh dương)
  4. MISO → 21 (tím)
  5. RST → 22 (trắng)
  6. GND → 6 (đen)
  7. 3.3V → 1 (đỏ) – khi vẽ dây này, chân 1 và chữ "3,3 V" nhấp nháy cam, hiện thêm cảnh báo nhỏ "Không dùng 5 V!"
  - IRQ có nhãn "để trống" màu xám.
- Phụ đề:
  - 0 s: "Hàn hàng chân vào RC522, rồi nối 7 dây sang Pi. Chân IRQ để trống."
  - 6 s: "SDA vào chân 24, SCK vào chân 23."
  - 14 s: "MOSI vào chân 19, MISO vào chân 21, RST vào chân 22."
  - 26 s: "GND vào chân 6. Cuối cùng 3.3V vào chân 1, tuyệt đối không dùng 5 V."

## Cảnh 7 · Thử đầu đọc · 12 giây
- Hình: terminal gõ `python3 pi/reader_service.py --register`; một tấm thẻ HistoBox trượt xuống đặt lên RC522, có sóng tròn tỏa ra từ thẻ; terminal in `UID 88:04:A2:8F`. Thẻ nhấc lên rồi đặt lại, in lại đúng mã đó.
- Phụ đề:
  - 0 s: "Chạy reader_service.py với tham số --register."
  - 5 s: "Đặt chip sát mặt RC522, cách tối đa 2 cm. Mỗi lần đặt phải in ra đúng một mã."

## Cảnh 8 · Bước 3/6 – Đăng ký thẻ · 16 giây
- Hình: 3 thẻ lần lượt đặt lên đầu đọc, mỗi lần một dòng được thêm vào khung `cards_map.json`: `"88:04:A2:8F": "TRAN-NV01"`, `"88:04:1B:3C": "TRAN-SK01"`, `"88:04:7E:51": "TRAN-DT01"`. Sau đó một kính lúp quét qua danh sách, hiện dấu tích "Không trùng mã".
- Phụ đề:
  - 0 s: "Dán chip vào thẻ đã in, cùng một vị trí trên mọi thẻ."
  - 5 s: "Đặt từng thẻ, chép mã in ra vào pi/cards_map.json."
  - 11 s: "Kiểm tra không có hai thẻ trùng mã. Trùng thì thay chip dự phòng. Chưa khóa chip bằng NFC Tools."

## Cảnh 9 · Bước 4/6 – Đèn LED RGB · 18 giây
- Hình: LED RGB 4 chân, chân dài nhất có nhãn "chân chung (−)". 3 điện trở 220 Ω. Vẽ dây: chân 29 → điện trở → chân đỏ; chân 31 → điện trở → chân xanh lá; chân 37 → điện trở → chân xanh dương; chân chung → chân 39 (đen). Sau đó LED sáng lần lượt đỏ → xanh lá → xanh dương.
- Phụ đề:
  - 0 s: "Chân dài nhất của LED là chân chung, nối vào GND chân 39."
  - 6 s: "Mỗi màu đi qua một điện trở 220 Ω: đỏ chân 29, xanh lá chân 31, xanh dương chân 37."
  - 13 s: "Nếu LED loại chung cực dương: chân dài nối 3,3 V và sửa LED_COMMON_ANODE = True."

## Cảnh 10 · Bước 4/6 – Còi qua transistor S8050 · 20 giây
- Hình: sơ đồ mạch: chân 2 (5 V, dây đỏ) → còi (+); còi (−) → chân C của S8050; chân 16 → điện trở 1 kΩ → chân B; chân E → chân 20 (đen). Phóng to transistor: mặt phẳng có chữ hướng ra, chân chĩa xuống, nhãn E – B – C từ trái sang phải. Cuối cảnh còi rung với các vòng sóng âm "bíp".
- Phụ đề:
  - 0 s: "Chân GPIO không đủ dòng cho còi, nên dùng transistor S8050 làm công tắc."
  - 7 s: "5 V chân 2 vào cực dương còi. Cực âm còi vào chân C. Chân 16 qua điện trở 1 kΩ vào chân B. Chân E vào GND chân 20."
  - 15 s: "Thứ tự chân thường là E–B–C, nhưng hãy tra bảng dữ liệu của đúng mã in trên thân."

## Cảnh 11 · Bước 4/6 – Ba nút A, B, C · 12 giây
- Hình: 3 nút tròn A, B, C. Dây: chân 11 → A, chân 13 → B, chân 15 → C; chân còn lại của 3 nút nối chung → chân 14 (đen). Từng nút được "bấm" (lún xuống) và sáng chữ "nhận nút A/B/C".
- Phụ đề:
  - 0 s: "Nút A vào chân 11, B vào chân 13, C vào chân 15. Chân còn lại của cả ba nối chung vào GND chân 14."
  - 7 s: "Không cần điện trở. Chạy đoạn lệnh thử trong docs/07, mục 6.4."

## Cảnh 12 · Bước 5/6 – Kim tự tháp mica · 20 giây
- Hình: một tấm hình thang cân có ghi kích thước: cạnh lớn 21 cm, cạnh nhỏ 3,5 cm, chiều cao 14,85 cm. Nhân thành 4 tấm, ghép lại thành kim tự tháp. Kim tự tháp lật ngược, đầu nhỏ hạ xuống đúng tâm một màn hình nằm ngửa đang hiển thị 4 hình cọc Bạch Đằng; bên trong kim tự tháp hiện ảnh cọc lơ lửng.
- Phụ đề:
  - 0 s: "Cắt 4 tấm mica hình thang: cạnh lớn 21 cm, cạnh nhỏ 3,5 cm, cao 14,85 cm."
  - 7 s: "Ghép thành kim tự tháp, úp ngược: đầu nhỏ chạm đúng tâm màn hình."
  - 14 s: "Che mái đen phía trên. Phòng càng tối, hologram càng rõ."

## Cảnh 13 · Bước 5/6 – Bố trí trong hộp · 16 giây
- Hình: mặt cắt hộp: mái che đen trên cùng, kim tự tháp, màn hình nằm ngửa; bên dưới Pi có quạt, loa; khe thẻ bên trái với RC522 dán ngay dưới khe; LED và 3 nút ở mặt trước. Hai cáp HDMI: HDMI 0 (sát USB-C) → màn hình nằm ngửa, HDMI 1 → máy chiếu (biểu tượng máy chiếu bên ngoài hộp).
- Phụ đề:
  - 0 s: "RC522 dán ngay dưới khe thẻ, mặt ăng-ten hướng lên. Không để kim loại đè lên."
  - 8 s: "HDMI 0 sát cổng nguồn ra màn hình hologram, HDMI 1 ra máy chiếu."

## Cảnh 14 · Bước 6/6 – Chạy và nghiệm thu · 16 giây
- Hình: terminal `python3 pi/reader_service.py`; bên cạnh danh sách nghiệm thu, các dòng lần lượt được tích: "Cắm thẻ: đèn xanh lá + 1 bíp", "Rút thẻ: về màn chờ ≤ 0,6 giây", "Để yên 5 phút không báo rút", "Đúng: xanh + 2 bíp · Sai: đỏ + bíp dài", "Bật máy ≤ 60 giây hai màn hình đúng chế độ".
- Phụ đề:
  - 0 s: "Chạy dịch vụ đọc thẻ và mở 2 màn hình: mode=screen và mode=holo."
  - 8 s: "Kiểm tra theo bảng nghiệm thu, ghi kết quả vào HANDOFF-LOG.md."

## Cảnh 15 · Kết · 8 giây
- Hình: logo HistoBox; dòng nhỏ "Chi tiết: docs/07-lap-rap-phan-cung.md"; dòng nhỏ hơn "Video hoạt hình minh họa · sơ đồ chưa lắp thử trên thiết bị thật".
- Phụ đề (0 s): "Chúc các bạn lắp ráp thành công! Gặp lỗi, xem bảng lỗi hay gặp ở cuối file docs/07."

---

**Tổng thời lượng:** 238 giây (khoảng 4 phút).
