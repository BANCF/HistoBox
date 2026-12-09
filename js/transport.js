// transport.js – Nhận sự kiện thẻ từ 3 nguồn, phát ra cùng một kiểu sự kiện:
//   1. WebSocket tới dịch vụ đọc thẻ trên Raspberry Pi
//   2. Web NFC (Chrome trên Android) – chạm thẻ ngay trong trang
//   3. Giả lập – bấm nút trên màn hình
// Sự kiện: insert {card, uid, source} · remove {} · answer {choice} · unknown {uid} · result {...} · status {text, ok}

export class Transport {
  constructor() { this.handlers = {}; this.ws = null; this.wsUrl = null; }

  on(name, fn) { (this.handlers[name] ||= []).push(fn); return this; }
  emit(name, data = {}) { (this.handlers[name] || []).forEach(fn => fn(data)); }

  // ---- 1. WebSocket (Raspberry Pi) ----
  connectWS(url) {
    this.wsUrl = url;
    const open = () => {
      let ws;
      try { ws = new WebSocket(url); } catch (e) { this.emit('status', { ok: false, text: 'Không mở được kết nối trạm' }); return; }
      this.ws = ws;
      ws.onopen = () => this.emit('status', { ok: true, text: 'Đã nối trạm' });
      ws.onclose = () => { this.emit('status', { ok: false, text: 'Mất kết nối trạm, đang thử lại…' }); setTimeout(open, 3000); };
      ws.onerror = () => {};
      ws.onmessage = ev => {
        let m; try { m = JSON.parse(ev.data); } catch { return; }
        if (m.evt === 'insert' && m.card) this.emit('insert', { card: m.card, uid: m.uid, source: 'station' });
        else if (m.evt === 'remove') this.emit('remove', { source: 'station' });
        else if (m.evt === 'answer') this.emit('answer', { choice: Number(m.choice) });
        else if (m.evt === 'unknown') this.emit('unknown', { uid: m.uid });
        else if (m.evt) this.emit(m.evt, m);
      };
    };
    open();
  }

  /** Gửi lệnh cho trạm (đèn, còi) hoặc nhờ trạm chuyển tiếp cho cửa sổ khác (relay). */
  send(obj) {
    if (this.ws && this.ws.readyState === 1) this.ws.send(JSON.stringify(obj));
  }

  // ---- 2. Web NFC (Android) ----
  static nfcSupported() { return 'NDEFReader' in window; }

  async startNFC(uidMap = {}) {
    const reader = new NDEFReader();
    await reader.scan();                     // trình duyệt sẽ hỏi quyền NFC
    reader.onreading = e => {
      const id = parseNdef(e.message) || uidMap[(e.serialNumber || '').toUpperCase()];
      if (id) this.emit('insert', { card: id, uid: e.serialNumber, source: 'nfc' });
      else this.emit('unknown', { uid: e.serialNumber });
    };
    reader.onreadingerror = () => this.emit('status', { ok: false, text: 'Không đọc được thẻ, chạm lại' });
  }

  // ---- 3. Giả lập ----
  simulateInsert(id) { this.emit('insert', { card: id, source: 'sim' }); }
  simulateRemove() { this.emit('remove', { source: 'sim' }); }
}

/** Lấy mã thẻ từ bản ghi NDEF: URL có ?id=TRAN-NV01, hoặc bản ghi chữ "TRAN-NV01". */
export function parseNdef(message) {
  for (const rec of message?.records || []) {
    try {
      const dec = new TextDecoder(rec.encoding || 'utf-8');
      const txt = dec.decode(rec.data);
      if (rec.recordType === 'url' || rec.recordType === 'absolute-url') {
        const u = new URL(txt);
        return u.searchParams.get('id') || u.pathname.split('/').filter(Boolean).pop();
      }
      if (rec.recordType === 'text' && /^[A-Z]{2,8}-[A-Z]{2}\d{2}$/.test(txt.trim())) return txt.trim();
    } catch { /* bỏ qua bản ghi lỗi */ }
  }
  return null;
}
