// logger.js – Ghi mỗi lượt chơi để làm minh chứng; xuất ra file CSV mở bằng Excel
// Lưu ý: tuyệt đối không lưu họ tên hay dữ liệu cá nhân học sinh.
const KEY = 'histobox_log_v1';
const META_KEY = 'histobox_log_meta_v1';
const COLS = [
  'thoi_gian', 'che_do', 'ma_buoi', 'nhom', 'doi', 'the',
  'su_kien', 'cau_hoi', 'chon', 'dung', 'ms', 'ghi_chu',
];

export class Logger {
  constructor(mode) {
    this.mode = mode;
    // Đọc số liệu cũ từ localStorage (giữ nguyên khóa để tương thích dữ liệu trước đây)
    try {
      const saved = JSON.parse(localStorage.getItem(KEY) || '[]');
      this.rows = Array.isArray(saved) ? saved : [];
    } catch {
      this.rows = [];
    }
    // Đọc mã buổi và nhóm thử nghiệm đã nhập ở bảng giả lập
    this.meta = { ma_buoi: '', nhom: '' };
    try {
      const savedMeta = JSON.parse(localStorage.getItem(META_KEY) || '{}');
      if (savedMeta && typeof savedMeta === 'object') {
        this.meta.ma_buoi = String(savedMeta.ma_buoi ?? '');
        this.meta.nhom = String(savedMeta.nhom ?? '');
      }
    } catch {
      /* bộ nhớ trình duyệt bị chặn hoặc dữ liệu hỏng */
    }
  }

  getMeta() {
    return { ma_buoi: this.meta.ma_buoi, nhom: this.meta.nhom };
  }

  setMeta({ ma_buoi, nhom } = {}) {
    if (ma_buoi !== undefined) this.meta.ma_buoi = String(ma_buoi).trim();
    if (nhom !== undefined) this.meta.nhom = String(nhom).trim();
    try {
      localStorage.setItem(META_KEY, JSON.stringify(this.meta));
    } catch {
      /* bộ nhớ trình duyệt đầy hoặc bị chặn */
    }
  }

  add(event, data = {}) {
    const row = {
      thoi_gian: new Date().toLocaleString('vi-VN'),
      che_do: this.mode,
      ma_buoi: data.ma_buoi ?? this.meta.ma_buoi,
      nhom: data.nhom ?? this.meta.nhom,
      doi: data.team ?? '',
      the: data.card ?? '',
      su_kien: event,
      cau_hoi: data.question ?? '',
      chon: data.choice ?? '',
      dung: data.correct === undefined ? '' : (data.correct ? 1 : 0),
      ms: data.ms ?? '',
      ghi_chu: data.note ?? '',
    };
    this.rows.push(row);
    try { localStorage.setItem(KEY, JSON.stringify(this.rows)); } catch { /* bộ nhớ trình duyệt đầy hoặc bị chặn */ }
  }

  clear() { this.rows = []; try { localStorage.removeItem(KEY); } catch {} }

  download() {
    // Dòng cũ thiếu cột mới (ma_buoi, nhom) sẽ để trống thay vì ghi "undefined"
    const esc = v => `"${String(v ?? '').replace(/"/g, '""')}"`;
    // Giữ BOM UTF-8 (\uFEFF) và dấu phẩy để Excel mở đúng tiếng Việt
    const csv = '\uFEFF' + [COLS.join(','), ...this.rows.map(r => COLS.map(c => esc(r[c])).join(','))].join('\r\n');
    const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' }));
    const a = Object.assign(document.createElement('a'), { href: url, download: `histobox-so-lieu-${Date.now()}.csv` });
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 2000);
  }
}
