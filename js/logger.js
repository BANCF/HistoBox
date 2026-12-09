// logger.js – Ghi mỗi lượt chơi để làm minh chứng; xuất ra file CSV mở bằng Excel
const KEY = 'histobox_log_v1';
const COLS = ['thoi_gian', 'che_do', 'doi', 'the', 'su_kien', 'cau_hoi', 'chon', 'dung', 'ms', 'ghi_chu'];

export class Logger {
  constructor(mode) {
    this.mode = mode;
    try { this.rows = JSON.parse(localStorage.getItem(KEY) || '[]'); } catch { this.rows = []; }
  }

  add(event, data = {}) {
    const row = {
      thoi_gian: new Date().toLocaleString('vi-VN'),
      che_do: this.mode, doi: data.team ?? '', the: data.card ?? '', su_kien: event,
      cau_hoi: data.question ?? '', chon: data.choice ?? '', dung: data.correct === undefined ? '' : (data.correct ? 1 : 0),
      ms: data.ms ?? '', ghi_chu: data.note ?? '',
    };
    this.rows.push(row);
    try { localStorage.setItem(KEY, JSON.stringify(this.rows)); } catch { /* bộ nhớ trình duyệt đầy hoặc bị chặn */ }
  }

  clear() { this.rows = []; try { localStorage.removeItem(KEY); } catch {} }

  download() {
    const esc = v => `"${String(v).replace(/"/g, '""')}"`;
    const csv = '﻿' + [COLS.join(','), ...this.rows.map(r => COLS.map(c => esc(r[c])).join(','))].join('\r\n');
    const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' }));
    const a = Object.assign(document.createElement('a'), { href: url, download: `histobox-so-lieu-${Date.now()}.csv` });
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 2000);
  }
}
