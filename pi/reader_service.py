#!/usr/bin/env python3
"""
HistoBox – dịch vụ chạy trên Raspberry Pi 4.

Việc của chương trình:
  1. Đọc thẻ bằng đầu đọc RC522 (SPI), báo "cắm thẻ" / "rút thẻ".
  2. Đổi mã chip (UID) thành mã thẻ (card_id) theo file cards_map.json.
  3. Gửi sự kiện cho Web App qua WebSocket (cổng 8765).
  4. Điều khiển đèn LED RGB, còi và 3 nút trả lời A, B, C.
  5. Phục vụ chính Web App ở http://localhost:8000 để chạy không cần mạng.

Chạy:
  python3 reader_service.py            # chạy thật trên Pi
  python3 reader_service.py --register # chỉ in UID khi cắm thẻ, để điền cards_map.json
  python3 reader_service.py --mock     # chạy thử trên máy tính, gõ lệnh thay cho thẻ

Sơ đồ chân (đánh số kiểu BOARD = số chân vật lý trên Pi):
  RC522: SDA→24  SCK→23  MOSI→19  MISO→21  RST→22  3.3V→1  GND→6
  LED RGB (chung cực âm, qua điện trở 220Ω): đỏ→29 (GPIO5)  xanh lá→31 (GPIO6)  xanh dương→37 (GPIO26)
  Còi chủ động 5V qua transistor S8050: chân điều khiển→16 (GPIO23)
  Nút A→11 (GPIO17)  B→13 (GPIO27)  C→15 (GPIO22); chân kia của nút nối GND
"""
import argparse
import asyncio
import functools
import http.server
import json
import os
import sys
import threading
import time

try:
    import websockets
except ImportError:
    sys.exit("Thiếu thư viện websockets. Cài: pip3 install -r requirements.txt")

HERE = os.path.dirname(os.path.abspath(__file__))
WEB_ROOT = os.path.dirname(HERE)                 # thư mục histobox/ (chứa index.html)
MAP_FILE = os.path.join(HERE, "cards_map.json")

WS_PORT = 8765
HTTP_PORT = 8000
POLL_SECONDS = 0.15
MISS_TO_REMOVE = 3          # mất thẻ 3 lần đọc liên tiếp mới coi là đã rút (tránh nhấp nháy)

PIN_R, PIN_G, PIN_B = 29, 31, 37
PIN_BUZZER = 16
PIN_BUTTONS = {11: 0, 13: 1, 15: 2}
LED_COMMON_ANODE = False    # đổi thành True nếu LED loại chung cực dương


def load_map():
    try:
        with open(MAP_FILE, encoding="utf-8") as f:
            data = json.load(f)
        return {k.upper(): v for k, v in data.items() if not k.startswith("_")}
    except FileNotFoundError:
        return {}


# ---------------------------------------------------------------- Phần cứng
class Hardware:
    """Đèn, còi, nút bấm. Không có RPi.GPIO (chạy trên máy tính) thì chỉ in ra màn hình."""

    def __init__(self, on_button, mock=False):
        self.mock = mock
        self.lock = threading.Lock()
        if mock:
            return
        import RPi.GPIO as GPIO
        self.GPIO = GPIO
        GPIO.setwarnings(False)
        if GPIO.getmode() is None:
            GPIO.setmode(GPIO.BOARD)            # cùng kiểu đánh số với thư viện mfrc522
        for p in (PIN_R, PIN_G, PIN_B, PIN_BUZZER):
            GPIO.setup(p, GPIO.OUT, initial=GPIO.LOW)
        for pin, choice in PIN_BUTTONS.items():
            GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
            GPIO.add_event_detect(pin, GPIO.FALLING, bouncetime=300,
                                  callback=lambda _ch, c=choice: on_button(c))
        self.color("yellow")

    def _out(self, pin, on):
        if not self.mock:
            self.GPIO.output(pin, (not on) if LED_COMMON_ANODE and pin != PIN_BUZZER else on)

    def color(self, name):
        r, g, b = {"off": (0, 0, 0), "yellow": (1, 1, 0), "green": (0, 1, 0), "red": (1, 0, 0),
                   "blue": (0, 0, 1), "white": (1, 1, 1)}[name]
        if self.mock:
            print(f"  [đèn] {name}")
            return
        self._out(PIN_R, r); self._out(PIN_G, g); self._out(PIN_B, b)

    def beep(self, times=1, length=0.08, gap=0.08):
        for _ in range(times):
            if self.mock:
                print("  [còi] bíp")
            self._out(PIN_BUZZER, True); time.sleep(length)
            self._out(PIN_BUZZER, False); time.sleep(gap)

    def pattern(self, name):
        """Chạy hiệu ứng trong luồng riêng để không làm chậm việc đọc thẻ."""
        def run():
            with self.lock:
                if name == "insert":
                    self.color("green"); self.beep(1)
                elif name == "correct":
                    self.color("green"); self.beep(2); time.sleep(1.2)
                elif name == "wrong":
                    self.color("red"); self.beep(1, 0.5); time.sleep(1.0)
                elif name == "combo":
                    for c in ("red", "yellow", "green", "blue", "white") * 2:
                        self.color(c); time.sleep(0.12)
                    self.beep(3)
                elif name == "unknown":
                    for _ in range(3):
                        self.color("red"); time.sleep(0.15); self.color("off"); time.sleep(0.15)
                elif name == "remove":
                    pass
                self.color("green" if service.present_uid else "yellow")
        threading.Thread(target=run, daemon=True).start()


class CardReader:
    """Đọc UID thẻ bằng RC522. Đánh thức thẻ mỗi vòng (WUPA) rồi cho thẻ nghỉ (HALT) để vòng sau đọc lại được."""

    def __init__(self):
        from mfrc522 import MFRC522        # pip3 install mfrc522
        self.r = MFRC522()

    def detect(self):
        r = self.r
        st, _ = r.MFRC522_Request(r.PICC_REQALL)
        if st != r.MI_OK:
            st, _ = r.MFRC522_Request(r.PICC_REQALL)   # thử lại 1 lần, ăng-ten đôi khi lỡ nhịp
            if st != r.MI_OK:
                return None
        st, uid = r.MFRC522_Anticoll()
        if st != r.MI_OK or not uid:
            return None
        try:
            r.MFRC522_SelectTag(uid)
            buf = [r.PICC_HALT, 0]
            buf += r.CalulateCRC(buf)
            r.MFRC522_ToCard(r.PCD_TRANSCEIVE, buf)
        except Exception:
            pass
        # Lưu ý: thư viện chỉ đọc tầng 1 của UID. Với chip NTAG215 (UID 7 byte) đây là
        # 0x88 + 3 byte đầu. Đủ để phân biệt 15–30 thẻ; khi đăng ký thẻ, kiểm tra không trùng.
        return ":".join(f"{b:02X}" for b in uid[:4])


# ---------------------------------------------------------------- Dịch vụ
class Service:
    def __init__(self, args):
        self.args = args
        self.clients = set()
        self.cards = load_map()
        self.present_uid = None
        self.present_card = None
        self.loop = None
        self.hw = None

    # ---- gửi cho mọi cửa sổ Web App đang mở
    async def broadcast(self, msg, exclude=None):
        data = json.dumps(msg, ensure_ascii=False)
        for ws in list(self.clients):
            if ws is exclude:
                continue
            try:
                await ws.send(data)
            except Exception:
                self.clients.discard(ws)

    def post(self, msg):
        """Gọi từ luồng khác (đọc thẻ, nút bấm)."""
        if self.loop:
            asyncio.run_coroutine_threadsafe(self.broadcast(msg), self.loop)

    # ---- sự kiện thẻ
    def on_card(self, uid):
        if uid == self.present_uid:
            return
        self.present_uid = uid
        if self.args.register:
            print(f"UID: {uid}   (chép dòng này vào cards_map.json)")
            self.hw.pattern("insert")
            return
        if not self.args.mock:
            self.cards = load_map()           # đọc lại file để sửa bảng thẻ không cần khởi động lại
        card = self.cards.get(uid)
        if card:
            self.present_card = card
            print(f"Cắm thẻ {card}  (UID {uid})")
            self.hw.pattern("insert")
            self.post({"evt": "insert", "card": card, "uid": uid})
        else:
            self.present_card = None
            print(f"Thẻ lạ, UID {uid}: thêm vào cards_map.json")
            self.hw.pattern("unknown")
            self.post({"evt": "unknown", "uid": uid})

    def on_removed(self):
        if self.present_uid is None:
            return
        print("Rút thẻ")
        self.present_uid = None
        self.present_card = None
        self.hw.pattern("remove")
        if not self.args.register:
            self.post({"evt": "remove"})

    def on_button(self, choice):
        print(f"Nút {'ABC'[choice]}")
        self.post({"evt": "answer", "choice": choice})

    # ---- luồng đọc thẻ
    def reader_thread(self):
        reader = CardReader()
        misses = 0
        while True:
            uid = reader.detect()
            if uid:
                misses = 0
                self.on_card(uid)
            else:
                misses += 1
                if misses >= MISS_TO_REMOVE:
                    self.on_removed()
            time.sleep(POLL_SECONDS)

    def mock_thread(self):
        print("Chế độ thử. Gõ:  i TRAN-NV01  (cắm thẻ)  ·  r  (rút)  ·  a 0  (nút A)  ·  q  (thoát)")
        for line in sys.stdin:
            parts = line.strip().split()
            if not parts:
                continue
            if parts[0] == "i" and len(parts) > 1:
                self.present_uid = None
                self.cards = {parts[1].upper(): parts[1]}
                self.on_card(parts[1].upper())
            elif parts[0] == "r":
                self.on_removed()
            elif parts[0] == "a" and len(parts) > 1:
                self.on_button(int(parts[1]))
            elif parts[0] == "q":
                os._exit(0)

    # ---- WebSocket
    async def handler(self, ws, path=None):
        self.clients.add(ws)
        try:
            await ws.send(json.dumps({"evt": "hello", "station": "HB-01"}))
            if self.present_card:            # cửa sổ mới mở: báo luôn thẻ đang cắm
                await ws.send(json.dumps({"evt": "insert", "card": self.present_card, "uid": self.present_uid}))
            async for raw in ws:
                try:
                    msg = json.loads(raw)
                except ValueError:
                    continue
                if msg.get("cmd") == "feedback":
                    self.hw.pattern(msg.get("result", ""))
                elif "relay" in msg and isinstance(msg["relay"], dict):
                    await self.broadcast(msg["relay"], exclude=ws)
        finally:
            self.clients.discard(ws)

    async def main(self):
        self.loop = asyncio.get_running_loop()
        self.hw = Hardware(self.on_button, mock=self.args.mock)
        target = self.mock_thread if self.args.mock else self.reader_thread
        threading.Thread(target=target, daemon=True).start()
        if not self.args.no_http:
            start_http()
        async with websockets.serve(self.handler, "0.0.0.0", WS_PORT):
            print(f"WebSocket: ws://0.0.0.0:{WS_PORT}   Web App: http://localhost:{HTTP_PORT}")
            await asyncio.Future()


def start_http():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(Quiet, directory=WEB_ROOT)
    srv = http.server.ThreadingHTTPServer(("0.0.0.0", HTTP_PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="HistoBox – dịch vụ đọc thẻ")
    ap.add_argument("--mock", action="store_true", help="chạy thử không cần phần cứng")
    ap.add_argument("--register", action="store_true", help="chỉ in UID để đăng ký thẻ")
    ap.add_argument("--no-http", action="store_true", help="không phục vụ Web App ở cổng 8000")
    args = ap.parse_args()
    service = Service(args)
    try:
        asyncio.run(service.main())
    except KeyboardInterrupt:
        pass
    finally:
        if not args.mock:
            try:
                import RPi.GPIO as GPIO
                GPIO.cleanup()
            except Exception:
                pass
