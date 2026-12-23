// app.js – Điều phối HistoBox: nhận thẻ → hiện mô hình → đọc thuyết minh → câu hỏi → tính điểm → Bộ ba
import { Stage } from './scene.js';
import { Narrator } from './narrator.js';
import { Transport } from './transport.js';
import { Logger } from './logger.js';

const qs = new URLSearchParams(location.search);
// home: trang chủ giới thiệu dự án (khi mở địa chỉ gốc không có tham số)
// screen: màn chiếu lớp học · holo: cửa sổ hologram trên Pi · phone: điện thoại người xem
const HAS_APP_PARAM = ['mode', 'id', 'ws', 'autostart', 'pack'].some(k => qs.has(k));
const MODE = qs.get('mode') || (qs.get('id') ? 'phone' : (HAS_APP_PARAM ? 'screen' : 'home'));
document.body.dataset.mode = MODE;

const $ = id => document.getElementById(id);
// Các gói thẻ chính thức (data/<goi>.json), nạp chung khi địa chỉ không có ?pack=
const DEFAULT_PACKS = [
  'data/tran.json',          // TRAN – Đại Việt thời Trần
  'data/thang-long.json',    // TL – Kinh thành Thăng Long
  'data/dong-son.json',      // DS – Văn hóa Đông Sơn
  'data/dien-bien-phu.json', // DB – Chiến dịch Điện Biên Phủ
  'data/ho-chi-minh.json',   // HCM – Chủ tịch Hồ Chí Minh
  'data/hau-le.json',        // HL – Khởi nghĩa Lam Sơn – nhà Hậu Lê
];
const TYPE_NAME = { NV: 'Nhân vật', SK: 'Sự kiện', DT: 'Di sản', DD: 'Địa danh', TD: 'Triều đại', TP: 'Tác phẩm' };
// Nhãn đồng cổ 6 nhóm phân loại (ảnh cục bộ dùng chung với phôi thẻ in)
const TYPE_BADGE = {
  NV: 'assets/img/card-kit/nhan/nhan-nhan-vat.png',
  SK: 'assets/img/card-kit/nhan/nhan-su-kien.png',
  DT: 'assets/img/card-kit/nhan/nhan-di-san.png',
  DD: 'assets/img/card-kit/nhan/nhan-dia-danh.png',
  TD: 'assets/img/card-kit/nhan/nhan-trieu-dai.png',
  TP: 'assets/img/card-kit/nhan/nhan-tac-pham.png',
};
const TRUST = {
  quet_that: ['Quét từ hiện vật thật', 'ok'],
  phuc_dung: ['Phục dựng có căn cứ', 'mid'],
  minh_hoa: ['Hình minh họa', 'low'],
};

const state = {
  cards: {}, combos: [], uidMap: {}, current: null,
  phase: 'idle',                 // idle | showing | quiz | answered
  teams: [], turn: 0, history: [], qCount: {}, quizStart: 0, answeredThisCard: false,
  audioUnlocked: MODE !== 'screen' || qs.get('autostart') === '1',
};

const log = new Logger(MODE);
const transport = new Transport();
let stage = null, holoStage = null;

// Đồng bộ màu thanh trình duyệt di động theo từng chế độ
const themeMeta = document.querySelector('meta[name="theme-color"]');
if (themeMeta) {
  themeMeta.content = MODE === 'phone' ? '#f3ecdc' : (MODE === 'holo' ? '#000000' : '#0f0a09');
}

// Cập nhật nội dung phụ đề & vạch tiến độ câu thuyết minh (giữ tương thích #subs)
function setSub(text, progress = 0) {
  const el = $('subsText') || $('subs');
  if (el) el.textContent = text;
  const bar = $('subs');
  if (bar) bar.style.setProperty('--sub-progress', `${Math.max(0, Math.min(100, progress))}%`);
}

function replayEnter(el) {
  if (!el) return;
  el.classList.remove('enter');
  void el.offsetWidth;
  el.classList.add('enter');
}

const narrator = new Narrator({
  onSentence: (i, s) => {
    const total = Math.max(1, state.current?.narration?.length || 1);
    setSub(s.text, Math.round(((i + 1) / total) * 100));
    document.querySelectorAll('#hotspots li').forEach(li => li.classList.toggle('on', Number(li.dataset.at) <= i));
  },
  onEnd: () => { if (state.phase === 'showing') showQuiz(); },
  onSource: src => {
    $('voice').textContent = { audio: 'Giọng đọc: file thu âm', tts: 'Giọng đọc: giọng máy (tạm)', silent: 'Chưa có file thu âm, chỉ chạy phụ đề' }[src] || '';
  },
});

// ---------------- Khởi động ----------------
init().catch(err => { console.error(err); toast('Lỗi khởi động: ' + err.message, 8000); });

async function init() {
  // Trang chủ dự án: nạp riêng module js/home.js để Pi kiosk (?mode=screen/holo) không tốn tài nguyên
  if (MODE === 'home') {
    $('home').hidden = false;
    const { initHome } = await import('./home.js');
    await initHome();
    return;
  }

  // Không có ?pack= thì nạp tất cả gói chính thức: quét QR ?id=<mã thẻ> của gói nào cũng mở được,
  // trạm trên Pi nhận được mọi thẻ đã in. Có ?pack= thì chỉ nạp đúng gói đó (xem thử, trình diễn).
  const dsGoi = qs.get('pack') ? [qs.get('pack')] : DEFAULT_PACKS;
  const ketQua = await Promise.allSettled(dsGoi.map(p => fetch(p).then(r => {
    if (!r.ok) throw new Error(`${p}: HTTP ${r.status}`);
    return r.json();
  })));
  const packs = ketQua.filter(k => k.status === 'fulfilled').map(k => k.value);
  ketQua.filter(k => k.status === 'rejected').forEach(k => console.warn('[HistoBox] Không nạp được gói thẻ:', k.reason));
  if (!packs.length) throw new Error('Không nạp được gói thẻ nào');
  state.combos = [];
  state.uidMap = {};
  packs.forEach(pack => {
    pack.cards.forEach(c => { state.cards[c.card_id] = c; });
    state.combos.push(...(pack.combos || []));
    Object.assign(state.uidMap, pack.uid_map || {});
  });
  const tenGoi = packs.length === 1 ? packs[0].title : 'Bộ thẻ HistoBox';
  $('packTitle').textContent = tenGoi + (packs.some(p => p.sample) ? ' (nội dung mẫu)' : '');
  setTeams(MODE === 'phone' ? 1 : 2);

  if (MODE === 'holo') {
    $('holo').hidden = false;
    $('holoExit').hidden = true; $('holoHint').hidden = true;
    holoStage = new Stage($('holoCanvas'), { mode: 'holo' });
    if (qs.get('id')) holoStage.setCard(state.cards[qs.get('id')] || null);   // xem thử: ?mode=holo&id=TRAN-SK01
  } else {
    stage = new Stage($('stage'), { mode: 'orbit' });
  }

  bindTransport();
  bindUI();

  if (MODE === 'phone') {
    $('phoneActions').hidden = false;
    $('simToggle').hidden = true;
    if (Transport.nfcSupported()) $('btnNfc').hidden = false;
    const id = qs.get('id');
    if (id) onInsert({ card: id, source: 'url' });
  } else {
    const wsUrl = qs.get('ws') || `ws://${location.hostname || 'localhost'}:8765`;
    if (qs.get('ws') !== 'off') transport.connectWS(wsUrl);
    if (MODE === 'screen' && !state.audioUnlocked) $('start').hidden = false;
    $('idleHint').textContent = 'Không có trạm? Bấm nút "Giả lập" ở góc dưới để thử.';
  }
}

function bindTransport() {
  transport
    .on('insert', onInsert)
    .on('remove', onRemove)
    .on('answer', ({ choice }) => answer(choice))
    .on('unknown', ({ uid }) => { toast(`Thẻ chưa đăng ký. UID: ${uid}`, 6000); log.add('the_la', { note: uid }); })
    .on('status', ({ ok, text }) => {
      $('conn').textContent = text; $('conn').classList.toggle('ok', ok);
      if ($('holoStatus')) $('holoStatus').textContent = ok ? '' : text;
    })
    .on('result', m => flashHolo(m.result));
}

// ---------------- Luồng chính ----------------
function onInsert({ card: id, source }) {
  const card = state.cards[id];
  if (!card) { toast(`Thẻ ${id} không có trong gói thẻ`, 5000); log.add('the_khong_co', { card: id }); return; }

  if (MODE === 'holo') { holoStage.setCard(card); return; }

  narrator.stop();
  state.current = card; state.phase = 'showing'; state.answeredThisCard = false;
  stage.setCard(card);
  renderInfo(card);
  $('quiz').hidden = true; $('info').hidden = false; $('idle').hidden = true;
  if ($('stageHint')) $('stageHint').hidden = false;
  replayEnter($('info'));
  setSub('', 0);
  if (holoStage) holoStage.setCard(card);
  log.add('cam_the', { team: teamName(), card: id, note: source });

  state.history.push(id);
  if (state.history.length > 3) state.history.shift();
  checkCombo();

  if (MODE === 'phone') {
    $('btnStart').textContent = 'Nghe thuyết minh';
    setSub('Bấm "Nghe thuyết minh" hoặc "Xem hologram" để bắt đầu', 0);
  } else if (state.audioUnlocked) {
    narrator.start(card);
  }
}

function onRemove() {
  if (MODE === 'holo') { holoStage.setCard(null); return; }
  narrator.stop();
  if (state.current) log.add('rut_the', { team: teamName(), card: state.current.card_id });
  if (state.answeredThisCard) nextTurn();
  state.current = null; state.phase = 'idle';
  stage.setCard(null);
  updateScenePageBtn(null);
  $('info').hidden = true; $('quiz').hidden = true; $('idle').hidden = false;
  if ($('stageHint')) $('stageHint').hidden = true;
  setSub('', 0);
}

function renderInfo(card) {
  const typeLabel = TYPE_NAME[card.type] || card.type;
  $('type').textContent = typeLabel;
  $('type').dataset.t = card.type;
  const badge = $('typeBadge');
  if (badge) {
    const src = TYPE_BADGE[card.type];
    if (src) {
      badge.src = src;
      badge.alt = typeLabel;
      badge.hidden = false;
      $('type').hidden = true;
      badge.onerror = () => { badge.hidden = true; $('type').hidden = false; };
    } else {
      badge.hidden = true;
      $('type').hidden = false;
    }
  }
  const metaEl = $('cardMeta');
  if (metaEl) {
    metaEl.textContent = [card.card_id, card.century ? `Thế kỷ ${card.century}` : ''].filter(Boolean).join(' · ');
  }
  $('title').textContent = card.title;
  $('sub').textContent = [card.subtitle, card.years && !(card.subtitle || '').includes(card.years) ? card.years : ''].filter(Boolean).join(' · ');
  const [label, lvl] = TRUST[card.trust] || TRUST.minh_hoa;
  $('trust').textContent = 'Độ tin cậy hình ảnh: ' + label;
  $('trust').dataset.lvl = lvl;
  $('credit').textContent = card.credit ? 'Mô hình: ' + card.credit : '';
  const ul = $('hotspots'); ul.textContent = '';
  (card.hotspots || []).forEach(h => {
    const li = document.createElement('li');
    li.textContent = h.label; li.dataset.at = h.at ?? 0;
    ul.appendChild(li);
  });
  updateScenePageBtn(card);
}

// Ẩn/hiện nút mở trang sa bàn 3D tương tác (nếu thẻ khai báo scene_page)
function updateScenePageBtn(card) {
  const hasScenePage = Boolean(card?.scene_page);
  for (const id of ['btnScenePage', 'btnScenePageScreen']) {
    const btn = $(id);
    if (btn) btn.hidden = !hasScenePage;
  }
}

function showQuiz() {
  const card = state.current;
  if (!card || !(card.quiz || []).length) { state.phase = 'answered'; return; }
  const n = state.qCount[card.card_id] || 0;
  const q = card.quiz[n % card.quiz.length];
  state.qCount[card.card_id] = n + 1;
  state.q = q; state.qIndex = n % card.quiz.length;
  state.phase = 'quiz'; state.quizStart = performance.now();
  $('qText').textContent = q.q;
  const box = $('qOpts'); box.textContent = '';
  q.options.forEach((o, i) => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'opt';
    b.innerHTML = `<span class="k">${'ABC'[i]}</span><span class="t"></span>`;
    b.querySelector('.t').textContent = o;
    b.addEventListener('click', () => answer(i));
    box.appendChild(b);
  });
  $('qResult').textContent = ''; $('qResult').className = 'qresult';
  $('info').hidden = true; $('quiz').hidden = false;
  replayEnter($('quiz'));
  setSub(MODE === 'phone' ? 'Chọn đáp án đúng bên trên' : 'Chọn đáp án: nút A, B, C trên hộp hoặc phím 1, 2, 3', 100);
}

function answer(i) {
  if (state.phase !== 'quiz' || !(i >= 0 && i < 3)) return;
  const q = state.q, ok = i === q.answer;
  const ms = Math.round(performance.now() - state.quizStart);
  state.phase = 'answered'; state.answeredThisCard = true;
  if (ok) addScore(10);
  document.querySelectorAll('#qOpts .opt').forEach((b, k) => {
    b.disabled = true;
    if (k === q.answer) b.classList.add('right');
    if (k === i && !ok) b.classList.add('wrong');
  });
  $('qResult').textContent = ok ? 'Chính xác! +10 điểm' : `Chưa đúng. Đáp án: ${'ABC'[q.answer]}. ${q.options[q.answer]}`;
  $('qResult').className = 'qresult ' + (ok ? 'ok' : 'bad');
  transport.send({ cmd: 'feedback', result: ok ? 'correct' : 'wrong' });
  transport.send({ relay: { evt: 'result', result: ok ? 'correct' : 'wrong' } });
  flashHolo(ok ? 'correct' : 'wrong');
  log.add('tra_loi', { team: teamName(), card: state.current.card_id, question: state.qIndex + 1, choice: 'ABC'[i], correct: ok, ms });
  setSub(MODE === 'phone' ? 'Chạm thẻ khác để khám phá tiếp' : 'Rút thẻ để chuyển lượt cho đội tiếp theo', 100);
}

function checkCombo() {
  const h = state.history;
  if (h.length < 3 || new Set(h).size < 3) return;
  const combo = state.combos.find(c => c.cards.length === 3 && c.cards.every(id => h.includes(id)));
  if (!combo) return;
  addScore(combo.bonus || 30);
  state.history = [];
  $('comboName').textContent = combo.name;
  $('comboPts').textContent = `+${combo.bonus || 30} điểm cho ${teamName()}`;
  $('combo').hidden = false;
  setTimeout(() => { $('combo').hidden = true; }, 4000);
  transport.send({ cmd: 'feedback', result: 'combo' });
  flashHolo('combo');
  log.add('bo_ba', { team: teamName(), note: combo.id });
}

// ---------------- Đội chơi ----------------
function setTeams(n) {
  const old = state.teams;
  state.teams = Array.from({ length: n }, (_, i) => old[i] || { name: `Đội ${i + 1}`, score: 0 });
  state.turn = Math.min(state.turn, n - 1);
  renderScores();
}
function teamName() { return state.teams[state.turn]?.name || ''; }
function addScore(p) { state.teams[state.turn].score += p; renderScores(); }
function nextTurn() { state.turn = (state.turn + 1) % state.teams.length; renderScores(); }
function renderScores() {
  const box = $('scores'); box.textContent = '';
  if (MODE === 'phone' && state.teams.length === 1) {
    const s = document.createElement('span'); s.className = 'team on';
    s.textContent = `Điểm: ${state.teams[0].score}`; box.appendChild(s); return;
  }
  state.teams.forEach((t, i) => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'team' + (i === state.turn ? ' on' : '');
    b.textContent = `${t.name}: ${t.score}`;
    b.addEventListener('click', () => { state.turn = i; renderScores(); });
    box.appendChild(b);
  });
}

// ---------------- Hologram trên điện thoại ----------------
let wakeLock = null;
async function enterHolo() {
  $('holo').hidden = false;
  if (!holoStage) holoStage = new Stage($('holoCanvas'), { mode: 'holo' });
  holoStage.setCard(state.current);
  try { await $('holo').requestFullscreen?.(); } catch {}
  try { wakeLock = await navigator.wakeLock?.request('screen'); } catch {}
  if (state.current && state.phase === 'showing') narrator.start(state.current);
}
function exitHolo() {
  $('holo').hidden = true;
  try { if (document.fullscreenElement) document.exitFullscreen(); } catch {}
  try { wakeLock?.release(); } catch {}
  wakeLock = null;
}
function flashHolo(result) {
  const f = $('holoFlash'); if (!f) return;
  f.dataset.r = result; f.classList.remove('go'); void f.offsetWidth; f.classList.add('go');
}

// ---------------- Giao diện ----------------
function bindUI() {
  // Đang chiếu video dựng sẵn: chạm vào sân khấu để bỏ qua, xem luôn mô hình 3D
  $('stage')?.addEventListener('click', () => { if (stage?.videoPlaying) stage.skipVideo(); });
  $('btnReplay').addEventListener('click', () => { if (state.current) { state.phase = 'showing'; narrator.start(state.current); } });
  $('btnSkip').addEventListener('click', () => { if (state.phase === 'showing') { narrator.stop(); showQuiz(); } });
  $('btnUnlock').addEventListener('click', () => {
    state.audioUnlocked = true; $('start').hidden = true;
    if (state.current && state.phase === 'showing') narrator.start(state.current);
  });
  $('btnStart').addEventListener('click', () => {
    if (!state.current) return;
    state.phase = 'showing'; $('quiz').hidden = true; $('info').hidden = false;
    narrator.start(state.current); $('btnStart').textContent = 'Nghe lại';
  });
  $('btnHolo').addEventListener('click', () => { if (state.current) { state.phase = 'showing'; enterHolo(); } });
  // Mở trang sa bàn 3D tương tác độc lập trong cùng tab (có nút quay lại và lịch sử trình duyệt)
  const openScenePage = () => {
    if (!state.current?.scene_page) return;
    narrator.stop();
    location.href = state.current.scene_page;
  };
  $('btnScenePage')?.addEventListener('click', openScenePage);
  $('btnScenePageScreen')?.addEventListener('click', openScenePage);
  $('holoExit').addEventListener('click', exitHolo);
  $('btnNfc').addEventListener('click', async () => {
    try { await transport.startNFC(state.uidMap); toast('Đã bật đọc NFC: chạm thẻ vào lưng máy'); $('btnNfc').hidden = true; }
    catch (e) { toast('Máy này chưa cho phép đọc NFC trong trang: ' + e.message, 6000); }
  });

  // Bảng giả lập (hiện thêm ảnh thẻ thật nếu thẻ có khai báo card_image)
  const sc = $('simCards');
  Object.values(state.cards).forEach(c => {
    const b = document.createElement('button');
    b.type = 'button';
    if (c.card_image) {
      b.className = 'sim-card-btn';
      const img = document.createElement('img');
      img.src = c.card_image;
      img.alt = c.title;
      const span = document.createElement('span');
      span.textContent = c.card_id + ' · ' + c.title;
      b.append(img, span);
    } else {
      b.textContent = c.card_id + ' · ' + c.title;
    }
    b.addEventListener('click', () => transport.simulateInsert(c.card_id));
    sc.appendChild(b);
  });
  $('simRemove').addEventListener('click', () => transport.simulateRemove());
  document.querySelectorAll('[data-ans]').forEach(b => b.addEventListener('click', () => answer(Number(b.dataset.ans))));
  $('teamCount').addEventListener('change', e => setTeams(Number(e.target.value)));
  $('nextTurn').addEventListener('click', nextTurn);
  // Mã buổi và nhóm thử nghiệm (lưu localStorage trong Logger, gắn vào mọi dòng ghi sau đó)
  const meta = log.getMeta();
  const inSession = $('logSession'), inGroup = $('logGroup');
  if (inSession && inGroup) {
    inSession.value = meta.ma_buoi;
    inGroup.value = meta.nhom;
    const syncMeta = () => log.setMeta({ ma_buoi: inSession.value, nhom: inGroup.value });
    inSession.addEventListener('input', syncMeta);
    inGroup.addEventListener('input', syncMeta);
  }
  $('btnCsv').addEventListener('click', () => log.download());
  $('btnClearLog').addEventListener('click', () => { log.clear(); toast('Đã xóa số liệu đã ghi'); });
  $('simToggle').addEventListener('click', () => { $('sim').hidden = !$('sim').hidden; });

  document.addEventListener('keydown', e => {
    if (e.target.closest('input,select,textarea')) return;
    const k = e.key.toLowerCase();
    if (['1', '2', '3'].includes(k)) answer(Number(k) - 1);
    else if (['a', 'b', 'c'].includes(k)) answer('abc'.indexOf(k));
    else if (k === ' ') { e.preventDefault(); $('btnSkip').click(); }
    else if (k === 'r') $('btnReplay').click();
    else if (k === 's' && MODE !== 'phone') $('simToggle').click();
    else if (k === 'm' && holoStage) { holoStage.mirror = !holoStage.mirror; toast('Lật gương: ' + (holoStage.mirror ? 'bật' : 'tắt')); }
    else if (k === 'escape') exitHolo();
  });
}

let toastTimer;
function toast(msg, ms = 3000) {
  const t = $('toast'); t.textContent = msg; t.hidden = false;
  clearTimeout(toastTimer); toastTimer = setTimeout(() => { t.hidden = true; }, ms);
}
