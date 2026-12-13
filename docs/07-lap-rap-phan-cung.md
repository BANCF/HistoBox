# 07 – Hướng dẫn lắp ráp phần cứng Hộp HistoBox

Dành cho: thầy Bằng và HS3 (phụ trách phần cứng). Làm lần lượt từng phần, **lắp xong phần nào thử ngay phần đó** rồi mới sang phần sau. Sơ đồ chân trong file này khớp với code `pi/reader_service.py`; nếu đổi chân thì phải sửa cả code.

> Trạng thái: hướng dẫn soạn theo thiết kế, **chưa lắp thử trên thiết bị thật**. Lắp xong, ghi kết quả từng bước vào `HANDOFF-LOG.md` (việc T01, T06).

---

## 0. An toàn – đọc trước

1. **Rút nguồn Pi trước khi cắm hoặc rút bất kỳ dây nào.**
2. **RC522 chỉ dùng 3,3 V (chân 1).** Cắm nhầm 5 V là hỏng module.
3. Chân GPIO của Pi chỉ chịu 3,3 V. **Không bao giờ nối chân 5 V (chân 2, 4) vào chân GPIO** – hỏng Pi.
4. Kiểm tra lại dây theo bảng **hai lần** (một người đọc, một người dò) trước khi cắm nguồn.
5. Hàn thì có thầy cô bên cạnh, để mỏ hàn trên giá, làm ở chỗ thoáng.

---

## 1. Danh sách linh kiện

Đánh dấu khi đã có đủ:

**Phần chính (bắt buộc để chạy):**
- [ ] Raspberry Pi 4 Model B 4 GB + vỏ có quạt
- [ ] Nguồn USB-C 5 V 3 A (nên dùng nguồn chính hãng, nguồn yếu làm Pi treo)
- [ ] Thẻ nhớ microSD 32 GB
- [ ] Module đọc thẻ **RC522 13,56 MHz** (thường kèm hàng chân cắm, cần hàn)
- [ ] 15 thẻ nhựa PVC trắng có chip **NTAG215**, cỡ 54 × 85,6 mm (9 thẻ thi + dự phòng, phòng trường hợp trùng mã) + giấy decal A4
- [ ] 2 cáp micro-HDMI → HDMI
- [ ] Màn hình 19–22 inch (đặt nằm ngửa) + máy chiếu của lớp
- [ ] Loa mini có ampli, cắm jack 3,5 mm, nguồn USB

**Phần phản hồi (lắp sau, không có vẫn chạy được):**
- [ ] 1 LED RGB **chung cực âm** (4 chân) + 3 điện trở **220 Ω**
- [ ] 1 còi **chủ động** 5 V (loại tự kêu khi cấp điện, thường có tem dán trên mặt)
- [ ] 1 transistor **S8050** + 1 điện trở **1 kΩ**
- [ ] 3 nút nhấn (A, B, C)
- [ ] Dây cắm cái–cái và đực–cái (khoảng 30 sợi), mạch hàn lỗ nhỏ hoặc breadboard mini

**Phần vỏ hộp:**
- [ ] 4 tấm mica trong 2–3 mm cho kim tự tháp (xem mục 7)
- [ ] Khung hộp, mái che đen, khe cắm thẻ, băng keo 2 mặt, dây rút

**Dụng cụ:** mỏ hàn + thiếc, kìm cắt, tua vít, đồng hồ vạn năng (nếu có), máy tính để cài thẻ nhớ.

---

## 2. Sơ đồ 40 chân của Pi (chỉ ghi chân dùng đến)

Cầm Pi sao cho **hàng chân nằm ở mép trên, cổng USB/LAN quay sang phải**. Chân 1 ở góc trái, hàng dưới (có ô hàn hình vuông). Chân lẻ ở hàng dưới, chân chẵn ở hàng trên.

Hai hàng chân, đọc từ trái sang phải (ô trống = không dùng):

| Hàng dưới (lẻ) | Dùng cho | Hàng trên (chẵn) | Dùng cho |
|---|---|---|---|
| 1 · 3,3 V | RC522 3.3V | 2 · 5 V | Còi (+) |
| 3 | | 4 · 5 V | |
| 5 | | 6 · GND | RC522 GND |
| 7 | | 8 | |
| 9 · GND | | 10 | |
| 11 | Nút A | 12 | |
| 13 | Nút B | 14 · GND | Chung 3 nút |
| 15 | Nút C | 16 | Còi (qua 1 kΩ → S8050) |
| 17 · 3,3 V | | 18 | |
| 19 | RC522 MOSI | 20 · GND | S8050 chân E |
| 21 | RC522 MISO | 22 | RC522 RST |
| 23 | RC522 SCK | 24 | RC522 SDA |
| 25 · GND | | 26 | |
| 27, 29 | 29: LED đỏ | 28, 30 | |
| 31 | LED xanh lá | 32 | |
| 33, 35 | | 34 · GND | |
| 37 | LED xanh dương | 36, 38 | |
| 39 · GND | LED chân chung | 40 | |

Bảng tổng hợp (số chân vật lý, kiểu BOARD):

| Chân | Nối với | Chân | Nối với |
|---|---|---|---|
| 1 | RC522 3.3V | 2 | Còi (+) |
| 6 | RC522 GND | 14 | Chân chung của 3 nút |
| 11 | Nút A | 16 | Điện trở 1 kΩ → chân B của S8050 |
| 13 | Nút B | 20 | Chân E của S8050 |
| 15 | Nút C | 22 | RC522 RST |
| 19 | RC522 MOSI | 24 | RC522 SDA |
| 21 | RC522 MISO | 30 | – (GND dự phòng) |
| 23 | RC522 SCK | 39 | Chân chung LED (cực âm) |
| 29 | Điện trở 220 Ω → LED đỏ | 31 | Điện trở 220 Ω → LED xanh lá |
| 37 | Điện trở 220 Ω → LED xanh dương | | |

Gợi ý màu dây cho dễ dò: **đỏ** = nguồn (3,3 V / 5 V), **đen** = GND, màu khác cho tín hiệu.

---

## 3. Bước 1 – Cài thẻ nhớ và bật Pi (chưa nối gì)

1. Trên máy tính, dùng **Raspberry Pi Imager**: chọn Raspberry Pi 4 → **Raspberry Pi OS (64-bit)** → thẻ nhớ. Trong phần cài đặt: tên người dùng `pi`, đặt mật khẩu, Wi-Fi trường (nếu được phép), bật SSH.
2. Cắm thẻ nhớ, màn hình (cổng **HDMI 0** – cổng sát nguồn USB-C), chuột, bàn phím, rồi cắm nguồn.
3. Mở Terminal, chạy `sudo raspi-config`:
   - Interface Options → **SPI → Yes** (bắt buộc cho RC522)
   - Advanced Options → **Wayland → X11**
   - Finish, khởi động lại.
4. Chép dự án vào `/home/pi/histobox` (dùng `git clone` hoặc USB), rồi cài thư viện:
   ```bash
   sudo apt install -y python3-websockets python3-spidev python3-rpi.gpio
   pip3 install --break-system-packages mfrc522
   ```
5. Kiểm tra SPI đã bật: `ls /dev/spidev*` phải thấy `/dev/spidev0.0`.

✅ Xong khi: Pi lên màn hình desktop, có `/dev/spidev0.0`.

---

## 4. Bước 2 – Đầu đọc thẻ RC522 (quan trọng nhất)

**Hàn chân:** module RC522 thường bán rời hàng chân. Hàn hàng chân thẳng vào 8 lỗ (SDA, SCK, MOSI, MISO, IRQ, GND, RST, 3.3V). Mối hàn phải bóng, không dính sang lỗ bên cạnh.

**Nối dây (rút nguồn Pi trước):**

| Chân RC522 | Chân Pi |
|---|---|
| SDA | 24 |
| SCK | 23 |
| MOSI | 19 |
| MISO | 21 |
| IRQ | **để trống** |
| GND | 6 |
| RST | 22 |
| 3.3V | **1** |

**Thử:** cắm nguồn, mở Terminal:
```bash
cd /home/pi/histobox
python3 pi/reader_service.py --register
```
Đặt một thẻ PVC NTAG215 lên mặt module (sát, cách tối đa 2 cm). Màn hình in ra mã dạng `88:04:A2:8F`. Nhấc chip ra, đặt lại vài lần.

✅ Xong khi: mỗi lần đặt chip đều in đúng một mã, đặt lại vẫn ra mã cũ.

❌ Không in gì: kiểm tra lại SPI (bước 1.5), dây SDA/SCK/MOSI/MISO có bị đảo không, mối hàn. Đèn đỏ trên module RC522 không sáng = chưa có điện 3,3 V.

---

## 5. Bước 3 – Đăng ký thẻ

Làm sau khi đã **dán decal 2 mặt lên phôi thẻ PVC** (in bằng `tools/card-studio.html`, quy chuẩn ở `docs/02` mục 4b).

1. Chạy `python3 pi/reader_service.py --register`.
2. Đặt **lần lượt từng thẻ**, chép mã in ra vào `pi/cards_map.json`:
   ```json
   {
     "88:04:A2:8F": "TRAN-NV01",
     "88:04:1B:3C": "TRAN-SK01",
     "88:04:7E:51": "TRAN-DT01"
   }
   ```
3. **Kiểm tra không có hai thẻ trùng mã.** Thư viện hiện tại chỉ đọc được một phần mã của chip NTAG215 nên có khả năng (nhỏ) trùng. Nếu trùng: dùng thẻ PVC dự phòng thay cho thẻ đó (bóc decal dán sang).
4. Thẻ dự phòng cũng đăng ký luôn và ghi chú lại.

Ghi chú về chip:
- Chip nằm sẵn trong thẻ PVC (thường ở giữa thẻ). Cắm thẻ thử vài lần để chỉnh vị trí RC522 dưới khe cho đọc ổn định.
- **Chưa ghi và chưa khóa chip** bằng app NFC Tools cho tới khi có địa chỉ GitHub Pages chính thức. Hộp HistoBox chỉ đọc mã chip nên không cần ghi gì vẫn chạy. Khóa chip rồi thì không sửa được nữa.

✅ Xong khi: đủ 9 thẻ (và thẻ dự phòng) trong `cards_map.json`, không trùng mã.

---

## 6. Bước 4 – Đèn, còi, nút (phần phản hồi)

### 6.1. Đèn LED RGB (chung cực âm)

LED có 4 chân; **chân dài nhất là chân chung (cực âm)**. Ba chân còn lại là đỏ, xanh lá, xanh dương (thứ tự tùy loại, thử bằng cách chạm từng chân qua điện trở vào 3,3 V).

```
Chân 29 ──[220 Ω]── chân ĐỎ    ┐
Chân 31 ──[220 Ω]── chân XANH LÁ ├─ LED RGB ── chân dài (chung) ── Chân 39 (GND)
Chân 37 ──[220 Ω]── chân XANH DƯƠNG ┘
```

Nếu mua nhầm LED **chung cực dương**: chân dài nối **chân 1 (3,3 V)** thay vì GND, và sửa `LED_COMMON_ANODE = True` trong `pi/reader_service.py`.

### 6.2. Còi chủ động qua transistor S8050

GPIO không đủ dòng để kêu to, nên dùng transistor làm "công tắc".

```
Chân 2 (5V) ───────── Còi (+)          (chân dài / có dấu + trên còi)
                      Còi (−) ──────── C (chân cực góp của S8050)
Chân 16 ──[1 kΩ]──────────────────── B (chân gốc của S8050)
Chân 20 (GND) ─────────────────────── E (chân phát của S8050)
```

Chân S8050 (vỏ TO-92): cầm **mặt phẳng có chữ hướng về mình, chân chĩa xuống** → từ trái sang phải thường là **E – B – C**. Một số lô hàng khác thứ tự: tra bảng dữ liệu của đúng mã in trên thân trước khi hàn.

### 6.3. Ba nút A, B, C

Không cần điện trở (code đã bật điện trở kéo lên trong Pi).

```
Chân 11 ── Nút A ──┐
Chân 13 ── Nút B ──┼── Chân 14 (GND)
Chân 15 ── Nút C ──┘
```

### 6.4. Thử đèn, còi, nút

Chạy đoạn sau trong Terminal (dán cả khối):
```bash
python3 - <<'EOF'
import RPi.GPIO as GPIO, time
GPIO.setmode(GPIO.BOARD); GPIO.setwarnings(False)
for ten, chan in [("ĐỎ", 29), ("XANH LÁ", 31), ("XANH DƯƠNG", 37)]:
    GPIO.setup(chan, GPIO.OUT); print("Đèn", ten); GPIO.output(chan, 1); time.sleep(1); GPIO.output(chan, 0)
GPIO.setup(16, GPIO.OUT); print("Còi kêu 0,3 giây"); GPIO.output(16, 1); time.sleep(0.3); GPIO.output(16, 0)
for ten, chan in [("A", 11), ("B", 13), ("C", 15)]:
    GPIO.setup(chan, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    print("Bấm nút", ten, "...")
    while GPIO.input(chan): time.sleep(0.02)
    print("  -> nhận nút", ten); time.sleep(0.5)
GPIO.cleanup(); print("XONG")
EOF
```

✅ Xong khi: 3 màu sáng đúng thứ tự đỏ → xanh lá → xanh dương, còi bíp, bấm từng nút đều nhận đúng tên.

❌ Màu bị đảo: đổi dây giữa các chân 29/31/37. Đèn không sáng: kiểm tra chân chung có vào GND (chân 39) không, LED có phải loại chung cực dương không. Còi không kêu: kiểm tra chân E–B–C của S8050 và dấu (+) của còi.

---

## 7. Bước 5 – Kim tự tháp mica và hộp

### 7.1. Cắt 4 tấm mica

Kim tự tháp cho màn 20 inch: đáy 21 cm, đỉnh 3,5 cm, cao 12 cm. Mỗi mặt là **hình thang cân**:

| Cạnh | Kích thước |
|---|---|
| Cạnh lớn | 21 cm |
| Cạnh nhỏ | 3,5 cm |
| Chiều cao hình thang (đo trên mặt mica) | **14,85 cm** |

Cắt 4 tấm giống hệt nhau (nhờ cửa hàng cắt laser cho chuẩn), dán các cạnh bằng băng keo trong hoặc keo dán mica.

### 7.2. Đặt kim tự tháp

- **Úp ngược:** đầu nhỏ (3,5 cm) chạm màn hình, đặt **đúng tâm màn**; đầu to hướng lên.
- Màn hình nằm ngửa, chạy trang `?mode=holo`. Nhìn ngang qua từng mặt mica sẽ thấy mô hình lơ lửng bên trong.
- Phải có **mái che đen** phía trên và quanh hộp; phòng càng tối, hologram càng rõ.

### 7.3. Bố trí trong hộp

```
          ┌───────────── mái che đen ─────────────┐
          │            ╲             ╱              │
          │             ╲ kim tự tháp╱              │
          │              ╲  mica   ╱               │
          │═══════════ màn hình nằm ngửa ══════════│
          │   Pi 4 (có quạt)      loa             │
  khe thẻ ▶ [RC522 dán ngay dưới khe]   LED   (A)(B)(C)
          └────────────────────────────────────────┘
```

- **RC522 dán ngay dưới khe cắm thẻ, mặt ăng-ten (mặt có cuộn dây in) hướng lên khe.** Khoảng cách từ chip trong thẻ đến RC522 ≤ 2 cm.
- Không để vỏ kim loại, ốc vít, dây cáp đè lên RC522.
- Pi để chỗ thoáng, quạt không bị che. Đi dây gọn bằng dây rút.
- Cổng **HDMI 0** (sát USB-C) → màn hình nằm ngửa (hologram). Cổng **HDMI 1** → máy chiếu (màn chiếu).
- Loa cắm jack 3,5 mm của Pi, nguồn loa lấy từ cổng USB của Pi.

---

## 8. Bước 6 – Chạy toàn bộ

```bash
cd /home/pi/histobox
python3 pi/reader_service.py
```
Mở trên Pi: `http://localhost:8000/?mode=screen` (màn chiếu) và `http://localhost:8000/?mode=holo` (hologram).

Cho tự chạy khi bật máy (README mục 4, bước 7–8):
```bash
sudo cp pi/histobox.service /etc/systemd/system/
sudo systemctl enable --now histobox
```
và thêm dòng `@/home/pi/histobox/pi/kiosk.sh` vào `~/.config/lxsession/LXDE-pi/autostart`.

---

## 9. Kiểm tra nghiệm thu (ghi vào HANDOFF-LOG.md)

- [ ] Cắm từng thẻ: hiện đúng thẻ, đèn xanh lá + 1 bíp.
- [ ] Rút thẻ: về màn chờ trong khoảng **0,6 giây**.
- [ ] Để thẻ nằm yên **5 phút**: không tự báo rút thẻ.
- [ ] Trả lời đúng: đèn xanh + 2 bíp. Sai: đèn đỏ + bíp dài. Bộ ba: đổi màu liên tục + 3 bíp.
- [ ] 3 nút A, B, C trả lời được câu hỏi.
- [ ] Thẻ lạ (chưa đăng ký): đèn đỏ nháy.
- [ ] Bật nguồn, sau ≤ 60 giây hai màn hình đúng chế độ, có tiếng.
- [ ] Hologram vừa kim tự tháp, nhìn rõ khi có mái che.
- [ ] Chụp ảnh hộp, mặt trong và phần đấu dây để đưa vào hồ sơ dự thi.

## 10. Lỗi hay gặp

| Hiện tượng | Nguyên nhân thường gặp | Cách xử lý |
|---|---|---|
| Không đọc được thẻ | Chưa bật SPI; đảo dây MOSI/MISO; mối hàn hở | Làm lại bước 1.3; dò dây theo bảng mục 4 |
| Đọc lúc được lúc không | Thẻ xa RC522 quá 2 cm; có kim loại gần; nguồn yếu | Hạ RC522 sát khe; dùng nguồn 3 A chính hãng |
| Để thẻ yên vẫn báo rút | Thẻ lệch khỏi tâm ăng-ten | Làm gờ chặn để thẻ luôn nằm đúng chỗ |
| Hai thẻ ra cùng mã | Hạn chế thư viện đọc mã ngắn | Thay chip dự phòng cho một thẻ |
| Pi tự khởi động lại, biểu tượng tia sét | Nguồn yếu | Thay nguồn 5 V 3 A chính hãng |
| Hai màn hình hiện nhầm chế độ | Cắm đảo HDMI 0 / 1 | Đổi cáp, hoặc chỉnh `kiosk.sh` |
| Không có tiếng | Âm thanh đang ra HDMI | Chuột phải biểu tượng loa trên thanh tác vụ → chọn "AV Jack" |
