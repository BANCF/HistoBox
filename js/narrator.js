// narrator.js – Đọc thuyết minh và chạy phụ đề theo từng câu.
// Ưu tiên: file thu âm của học sinh (card.audio) → giọng máy tiếng Việt (nếu trình duyệt có) → chỉ chạy phụ đề.

export class Narrator {
  constructor({ onSentence = () => {}, onEnd = () => {}, onSource = () => {} } = {}) {
    this.onSentence = onSentence; this.onEnd = onEnd; this.onSource = onSource;
    this.token = 0; this.timers = []; this.audio = null; this.voice = null;
    if ('speechSynthesis' in window) {
      const pick = () => { this.voice = speechSynthesis.getVoices().find(v => (v.lang || '').toLowerCase().startsWith('vi')) || null; };
      pick(); speechSynthesis.addEventListener?.('voiceschanged', pick);
    }
  }

  /** Bắt đầu đọc một thẻ. Mỗi câu thuyết minh là chuỗi, hoặc {text, t} với t = giây bắt đầu trong file thu âm. */
  start(card) {
    this.stop();
    const token = ++this.token;
    this.card = card;
    this.sents = (card.narration || []).map(s => (typeof s === 'string' ? { text: s } : s));
    if (!this.sents.length) { this._done(token); return; }
    if (card.audio) this._playAudio(card.audio, token);
    else this._fallback(token);
  }

  stop() {
    this.token++;
    this.timers.forEach(clearTimeout); this.timers = [];
    if (this.audio) { this.audio.pause(); this.audio.src = ''; this.audio = null; }
    if ('speechSynthesis' in window) speechSynthesis.cancel();
  }

  skip() { const t = this.token; this.stop(); this._done(t + 1, true); }

  _done(token, skipped = false) {
    if (token !== this.token) return;
    this.onEnd({ skipped });
  }

  _emit(i, token) { if (token === this.token && i !== this._last) { this._last = i; this.onSentence(i, this.sents[i]); } }

  _playAudio(src, token) {
    const a = new Audio(src); this.audio = a; this._last = -1;
    const fail = () => { if (token === this.token) { this.audio = null; this._fallback(token); } };
    a.addEventListener('error', fail, { once: true });
    a.addEventListener('timeupdate', () => {
      const t = a.currentTime, dur = a.duration || 1;
      let idx = 0;
      if (this.sents.every(s => typeof s.t === 'number')) {
        this.sents.forEach((s, i) => { if (t >= s.t) idx = i; });
      } else {                                       // chưa có mốc giây: chia theo độ dài câu
        const total = this.sents.reduce((n, s) => n + s.text.length, 0);
        let acc = 0;
        for (let i = 0; i < this.sents.length; i++) { acc += this.sents[i].text.length; if (t / dur <= acc / total) { idx = i; break; } }
      }
      this._emit(idx, token);
    });
    a.addEventListener('ended', () => this._done(token), { once: true });
    this.onSource('audio');
    a.play().catch(fail);
  }

  _fallback(token) {
    if (this.voice) this._tts(token); else this._timed(token);
  }

  _tts(token) {
    this.onSource('tts'); this._last = -1;
    const say = i => {
      if (token !== this.token) return;
      if (i >= this.sents.length) { this._done(token); return; }
      this._emit(i, token);
      const u = new SpeechSynthesisUtterance(this.sents[i].text);
      u.lang = 'vi-VN'; u.voice = this.voice; u.rate = 0.95;
      u.onend = () => say(i + 1); u.onerror = () => say(i + 1);
      speechSynthesis.speak(u);
    };
    say(0);
  }

  _timed(token) {
    this.onSource('silent'); this._last = -1;
    let t = 0;
    this.sents.forEach((s, i) => {
      this.timers.push(setTimeout(() => this._emit(i, token), t));
      t += Math.max(2600, s.text.length * 70);
    });
    this.timers.push(setTimeout(() => this._done(token), t));
  }
}
