// home.js – Điều phối Trang chủ dự án HistoBox:
// - Hạt ánh sáng vàng đồng trên Hero, quạt thẻ 3D tương tác nghiêng theo chuột
// - Hiệu ứng cuộn từng nhịp (IntersectionObserver), thẻ lật 3D xem mặt trước/sau
// - Phòng trưng bày 3D trực tiếp (nạp lười Three.js khi cuộn tới để trang tải nhanh)

const $ = id => document.getElementById(id);
const REDUCED_MOTION = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;

export async function initHome() {
  initDongSonDrum();
  initLacFlock();
  initNav();
  initEmbers();
  initHeroFan();
  initReveals();
  initFlipCards();
  await initLiveGallery();
}

// ---------------- Mặt Trống Đồng Đông Sơn (kiểu Ngọc Lũ) xoay phía sau quạt thẻ ----------------
function initDongSonDrum() {
  const host = $('dongSonDrum');
  if (!host) return;

  const CX = 400, CY = 400;
  const f = n => n.toFixed(1);
  const pt = (r, a) => [CX + r * Math.cos(a), CY + r * Math.sin(a)];

  // 1. Mặt trời 14 tia ở chính giữa mặt trống + họa tiết chữ V lồng giữa các tia
  let sunHtml = `
    <circle cx="${CX}" cy="${CY}" r="46" fill="currentColor" fill-opacity="0.14" stroke="currentColor" stroke-width="1.8"/>
    <circle cx="${CX}" cy="${CY}" r="36" stroke="currentColor" stroke-width="1" stroke-opacity="0.72"/>
    <circle cx="${CX}" cy="${CY}" r="14" fill="currentColor" fill-opacity="0.22" stroke="currentColor" stroke-width="1.2"/>
  `;
  const rays = 14;
  for (let i = 0; i < rays; i++) {
    const a = (i * 2 * Math.PI) / rays;
    const spread = (Math.PI / rays) * 0.56;
    const [x1, y1] = pt(46, a - spread);
    const [x2, y2] = pt(128, a);
    const [x3, y3] = pt(46, a + spread);
    sunHtml += `<polygon points="${f(x1)},${f(y1)} ${f(x2)},${f(y2)} ${f(x3)},${f(y3)}" fill="currentColor" fill-opacity="0.24" stroke="currentColor" stroke-width="1.25"/>`;

    // Họa tiết chữ V lồng (lông công) nằm xen giữa hai tia mặt trời
    const am = ((i + 0.5) * 2 * Math.PI) / rays;
    const vSpread1 = (Math.PI / rays) * 0.34;
    const vSpread2 = (Math.PI / rays) * 0.22;
    const [vx1, vy1] = pt(112, am - vSpread1);
    const [vx2, vy2] = pt(60, am);
    const [vx3, vy3] = pt(112, am + vSpread1);
    const [ix1, iy1] = pt(114, am - vSpread2);
    const [ix2, iy2] = pt(78, am);
    const [ix3, iy3] = pt(114, am + vSpread2);
    const [dx, dy] = pt(102, am);
    sunHtml += `<polyline points="${f(vx1)},${f(vy1)} ${f(vx2)},${f(vy2)} ${f(vx3)},${f(vy3)}" stroke="currentColor" stroke-width="1" stroke-opacity="0.72"/>`;
    sunHtml += `<polyline points="${f(ix1)},${f(iy1)} ${f(ix2)},${f(iy2)} ${f(ix3)},${f(iy3)}" stroke="currentColor" stroke-width="0.9" stroke-opacity="0.62"/>`;
    sunHtml += `<circle cx="${f(dx)}" cy="${f(dy)}" r="2" fill="currentColor" fill-opacity="0.65"/>`;
  }

  // 2. Các vành hoa văn hình học bên trong: răng lược + vòng tròn tiếp tuyến + chấm tròn
  let geoHtml = `
    <circle cx="${CX}" cy="${CY}" r="132" stroke="currentColor" stroke-width="1.35"/>
    <circle cx="${CX}" cy="${CY}" r="146" stroke="currentColor" stroke-width="1.15"/>
    <circle cx="${CX}" cy="${CY}" r="166" stroke="currentColor" stroke-width="1.1"/>
    <circle cx="${CX}" cy="${CY}" r="198" stroke="currentColor" stroke-width="1.15"/>
    <circle cx="${CX}" cy="${CY}" r="214" stroke="currentColor" stroke-width="1.25"/>
  `;

  for (let i = 0; i < 96; i++) {
    const a = (i * 2 * Math.PI) / 96;
    const [x1, y1] = pt(134, a);
    const [x2, y2] = pt(144, a);
    geoHtml += `<line x1="${f(x1)}" y1="${f(y1)}" x2="${f(x2)}" y2="${f(y2)}" stroke="currentColor" stroke-width="1" stroke-opacity="0.72"/>`;
  }

  const tangentCount = 24;
  for (let i = 0; i < tangentCount; i++) {
    const a = (i * 2 * Math.PI) / tangentCount;
    const [cx, cy] = pt(182, a);
    const [tx1, ty1] = pt(171, a + 0.08);
    const [tx2, ty2] = pt(193, a + 0.17);
    geoHtml += `<circle cx="${f(cx)}" cy="${f(cy)}" r="10" stroke="currentColor" stroke-width="1.05" stroke-opacity="0.78"/>`;
    geoHtml += `<circle cx="${f(cx)}" cy="${f(cy)}" r="4.5" stroke="currentColor" stroke-width="0.85" stroke-opacity="0.65"/>`;
    geoHtml += `<circle cx="${f(cx)}" cy="${f(cy)}" r="1.6" fill="currentColor" fill-opacity="0.8"/>`;
    geoHtml += `<line x1="${f(tx1)}" y1="${f(ty1)}" x2="${f(tx2)}" y2="${f(ty2)}" stroke="currentColor" stroke-width="0.8" stroke-opacity="0.52"/>`;
  }

  for (let i = 0; i < 64; i++) {
    const a = (i * 2 * Math.PI) / 64;
    const [dx, dy] = pt(206, a);
    geoHtml += `<circle cx="${f(dx)}" cy="${f(dy)}" r="2" fill="currentColor" fill-opacity="0.7"/>`;
  }

  // 3. Vành 16 Chim Lạc bay ngược chiều kim đồng hồ (đặc trưng trống đồng Ngọc Lũ)
  let birdsHtml = `
    <circle cx="${CX}" cy="${CY}" r="220" stroke="currentColor" stroke-width="1.3"/>
    <circle cx="${CX}" cy="${CY}" r="312" stroke="currentColor" stroke-width="1.4"/>
  `;
  const birdCount = 16;
  const lacGlyph = 'M28,-1 L10,-3 L4,-10 L-5,-13 L1,-7 L-6,-6 L-12,-21 L-24,-24 L-16,-12 L-19,-3 L-32,-7 L-28,0 L-34,6 L-17,4 L-7,15 L-13,22 L-1,16 L6,4 L16,3 Z';
  for (let i = 0; i < birdCount; i++) {
    const a = (i * 2 * Math.PI) / birdCount;
    const deg = (i * 360) / birdCount;
    const [bx, by] = pt(266, a);
    birdsHtml += `<g transform="translate(${f(bx)},${f(by)}) rotate(${f(deg - 90)}) scale(1.06)">
      <path d="${lacGlyph}" fill="currentColor" fill-opacity="0.32" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"/>
      <circle cx="8" cy="-4.5" r="1.3" fill="currentColor" fill-opacity="0.85"/>
    </g>`;
  }

  // 4. Vành biên răng lược, chấm thoi và vòng hào quang ngoài cùng
  let outerHtml = `
    <circle cx="${CX}" cy="${CY}" r="318" stroke="currentColor" stroke-width="1.2"/>
    <circle cx="${CX}" cy="${CY}" r="342" stroke="currentColor" stroke-width="1.25"/>
    <circle cx="${CX}" cy="${CY}" r="366" stroke="currentColor" stroke-width="1.15"/>
    <circle cx="${CX}" cy="${CY}" r="384" stroke="currentColor" stroke-width="1" stroke-opacity="0.6"/>
  `;
  for (let i = 0; i < 120; i++) {
    const a = (i * 2 * Math.PI) / 120;
    const [x1, y1] = pt(320, a);
    const [x2, y2] = pt(339, a);
    outerHtml += `<line x1="${f(x1)}" y1="${f(y1)}" x2="${f(x2)}" y2="${f(y2)}" stroke="currentColor" stroke-width="0.95" stroke-opacity="0.65"/>`;
  }
  for (let i = 0; i < 72; i++) {
    const a = (i * 2 * Math.PI) / 72;
    const [dx, dy] = pt(354, a);
    outerHtml += `<polygon points="${f(dx)},${f(dy - 3.2)} ${f(dx + 2.6)},${f(dy)} ${f(dx)},${f(dy + 3.2)} ${f(dx - 2.6)},${f(dy)}" fill="currentColor" fill-opacity="0.58"/>`;
  }

  host.innerHTML = `<svg viewBox="0 0 800 800" fill="none">
    <g class="drum-spin">
      ${sunHtml}
      ${geoHtml}
      ${birdsHtml}
      ${outerHtml}
    </g>
    <g class="drum-outer">
      <circle cx="${CX}" cy="${CY}" r="375" stroke="currentColor" stroke-width="1" stroke-dasharray="3 9" stroke-opacity="0.48"/>
    </g>
  </svg>`;
}

// ---------------- Đàn 6 Chim Lạc Đông Sơn bay nhẹ quanh trang ----------------
function initLacFlock() {
  const flock = $('lacFlock');
  if (!flock) return;

  // Hình Chim Lạc Đông Sơn cách điệu (mỏ dài hướng sang phải +x, mào bay về sau, cánh sải, đuôi chẻ)
  const birdSvg = `
    <svg class="h-lac-svg" viewBox="0 0 120 56" fill="none">
      <path class="lac-body" d="M116 24 L84 20 L74 12 L58 7 L67 16 L54 18 L34 23 L6 16 L18 27 L4 35 L33 31 L56 30 L74 28 L87 26 Z" fill="currentColor" fill-opacity="0.32" stroke="currentColor" stroke-width="1.35" stroke-linejoin="round"/>
      <g class="lac-wing">
        <path d="M58 21 L44 3 L24 1 L39 14 L31 19 Z" fill="currentColor" fill-opacity="0.28" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/>
        <path d="M54 29 L43 49 L25 53 L38 38 L31 32 Z" fill="currentColor" fill-opacity="0.2" stroke="currentColor" stroke-width="1.1" stroke-linejoin="round"/>
      </g>
      <circle cx="81" cy="21.5" r="1.6" fill="currentColor" fill-opacity="0.9"/>
    </svg>`;

  const birds = [
    { top: '12%', dy: '-44px', dir: 1,  w: 108, op: 0.34, dur: '26s', delay: '-6s',  wing: '3.1s', bob: '4.6s', depth: 0.08 },
    { top: '24%', dy: '38px',  dir: -1, w: 78,  op: 0.24, dur: '34s', delay: '-19s', wing: '3.6s', bob: '5.4s', depth: 0.05 },
    { top: '42%', dy: '-30px', dir: 1,  w: 94,  op: 0.28, dur: '30s', delay: '-14s', wing: '2.8s', bob: '4.9s', depth: 0.07 },
    { top: '61%', dy: '48px',  dir: -1, w: 112, op: 0.36, dur: '24s', delay: '-9s',  wing: '2.9s', bob: '4.4s', depth: 0.09 },
    { top: '76%', dy: '-36px', dir: 1,  w: 66,  op: 0.2,  dur: '38s', delay: '-27s', wing: '3.8s', bob: '5.8s', depth: 0.04 },
    { top: '86%', dy: '26px',  dir: -1, w: 86,  op: 0.26, dur: '29s', delay: '-3s',  wing: '3.2s', bob: '5.1s', depth: 0.06 },
  ];

  flock.innerHTML = birds.map(b => `
    <div class="h-lac-track ${b.dir < 0 ? 'from-right' : ''}"
         style="--y:${b.top};--dy:${b.dy};--w:${b.w}px;--op:${b.op};--dur:${b.dur};--delay:${b.delay};--wing:${b.wing};--bob:${b.bob};--depth:${b.depth};">
      <div class="h-lac-bob">
        ${birdSvg}
      </div>
    </div>
  `).join('');

  if (REDUCED_MOTION) return;

  let ticking = false;
  window.addEventListener('scroll', () => {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => {
      flock.style.setProperty('--scroll-y', String(window.scrollY));
      ticking = false;
    });
  }, { passive: true });
}

// ---------------- Thanh điều hướng cố định & đánh dấu mục đang xem ----------------
function initNav() {
  const nav = $('homeNav');
  if (!nav) return;

  const onScroll = () => nav.classList.toggle('is-scrolled', window.scrollY > 24);
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  const links = [...nav.querySelectorAll('.h-nav-links a')];
  const sections = links.map(a => document.querySelector(a.getAttribute('href'))).filter(Boolean);
  if (!('IntersectionObserver' in window) || !sections.length) return;

  const io = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (!entry.isIntersecting) return;
      const id = '#' + entry.target.id;
      links.forEach(a => a.classList.toggle('is-active', a.getAttribute('href') === id));
    });
  }, { rootMargin: '-42% 0px -48% 0px' });

  sections.forEach(sec => io.observe(sec));
}

// ---------------- Hạt ánh sáng vàng đồng bay nhẹ ở nền Hero ----------------
function initEmbers() {
  const canvas = $('homeEmbers');
  if (!canvas || REDUCED_MOTION) return;
  const ctx = canvas.getContext('2d');
  if (!ctx) return;

  let w = 0, h = 0, raf = 0, running = true;
  const motes = Array.from({ length: 36 }, () => ({
    x: Math.random(),
    y: Math.random(),
    r: 0.9 + Math.random() * 2.1,
    vy: 0.00018 + Math.random() * 0.00038,
    vx: (Math.random() - 0.5) * 0.00016,
    phase: Math.random() * Math.PI * 2,
    warm: Math.random() > 0.25,
  }));

  function resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    w = canvas.clientWidth || window.innerWidth;
    h = canvas.clientHeight || window.innerHeight;
    canvas.width = Math.max(1, Math.floor(w * dpr));
    canvas.height = Math.max(1, Math.floor(h * dpr));
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  function frame(ts) {
    if (!running) return;
    ctx.clearRect(0, 0, w, h);
    const t = ts * 0.001;
    for (const m of motes) {
      m.y -= m.vy;
      m.x += m.vx + Math.sin(t + m.phase) * 0.00006;
      if (m.y < -0.04) { m.y = 1.04; m.x = Math.random(); }
      if (m.x < -0.02) m.x = 1.02;
      if (m.x > 1.02) m.x = -0.02;

      const alpha = 0.2 + 0.45 * (0.5 + 0.5 * Math.sin(t * 1.4 + m.phase));
      ctx.beginPath();
      ctx.arc(m.x * w, m.y * h, m.r, 0, Math.PI * 2);
      ctx.fillStyle = m.warm
        ? `rgba(234, 208, 147, ${alpha.toFixed(3)})`
        : `rgba(198, 72, 60, ${(alpha * 0.8).toFixed(3)})`;
      ctx.fill();
    }
    raf = requestAnimationFrame(frame);
  }

  resize();
  window.addEventListener('resize', resize, { passive: true });
  raf = requestAnimationFrame(frame);

  // Tự tạm dừng khi tab ẩn hoặc cuộn qua khỏi Hero để tiết kiệm pin/CPU
  const hero = canvas.closest('.h-hero');
  if ('IntersectionObserver' in window && hero) {
    new IntersectionObserver(([entry]) => {
      const visible = entry.isIntersecting && !document.hidden;
      if (visible && !running) { running = true; raf = requestAnimationFrame(frame); }
      else if (!visible && running) { running = false; cancelAnimationFrame(raf); }
    }).observe(hero);
  }
  document.addEventListener('visibilitychange', () => {
    if (document.hidden && running) { running = false; cancelAnimationFrame(raf); }
    else if (!document.hidden && !running) { running = true; raf = requestAnimationFrame(frame); }
  });
}

// ---------------- Quạt 3 thẻ Hero: nghiêng 3D theo chuột & bấm xoay chọn ----------------
function initHeroFan() {
  const stage = $('heroStage');
  const fan = $('heroFan');
  if (!stage || !fan) return;

  const cards = [...fan.querySelectorAll('.h-fan-card')];
  let activeIdx = 1; // Mặc định thẻ Sát Thát ở chính giữa
  let hovering = false;

  function applyPositions() {
    const n = cards.length;
    cards.forEach((card, i) => {
      card.classList.remove('pos-left', 'pos-center', 'pos-right', 'is-active');
      if (i === activeIdx) {
        card.classList.add('pos-center', 'is-active');
      } else if (i === (activeIdx + n - 1) % n) {
        card.classList.add('pos-left');
      } else {
        card.classList.add('pos-right');
      }
    });
  }

  cards.forEach((card, i) => {
    card.addEventListener('click', () => {
      activeIdx = i;
      applyPositions();
    });
  });

  if (!REDUCED_MOTION) {
    stage.addEventListener('pointermove', e => {
      hovering = true;
      const rect = stage.getBoundingClientRect();
      const nx = (e.clientX - rect.left) / Math.max(1, rect.width) - 0.5;
      const ny = (e.clientY - rect.top) / Math.max(1, rect.height) - 0.5;
      fan.style.setProperty('--rx', `${(-ny * 14).toFixed(2)}deg`);
      fan.style.setProperty('--ry', `${(nx * 18).toFixed(2)}deg`);
    });
    stage.addEventListener('pointerleave', () => {
      hovering = false;
      fan.style.setProperty('--rx', '0deg');
      fan.style.setProperty('--ry', '0deg');
    });

    // Tự luân phiên giới thiệu 3 thẻ mỗi 5,5 giây khi người xem chưa tương tác
    setInterval(() => {
      if (!hovering && !document.hidden) {
        activeIdx = (activeIdx + 1) % cards.length;
        applyPositions();
      }
    }, 5500);
  }
}

// ---------------- Hiệu ứng xuất hiện khi cuộn tới từng khối ----------------
function initReveals() {
  const nodes = [...document.querySelectorAll('[data-reveal]')];
  if (!nodes.length) return;
  if (REDUCED_MOTION || !('IntersectionObserver' in window)) {
    nodes.forEach(n => n.classList.add('is-in'));
    return;
  }

  const io = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (!entry.isIntersecting) return;
      entry.target.classList.add('is-in');
      io.unobserve(entry.target);
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -36px 0px' });

  nodes.forEach(n => io.observe(n));
}

// ---------------- Lật thẻ 3D xem mặt trước / mặt sau ----------------
function initFlipCards() {
  document.querySelectorAll('.h-flip-card').forEach(card => {
    const toggle = () => card.classList.toggle('is-flipped');
    card.addEventListener('click', toggle);
    card.addEventListener('keydown', e => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        toggle();
      }
    });

    if (!REDUCED_MOTION) {
      card.addEventListener('pointermove', e => {
        const rect = card.getBoundingClientRect();
        const nx = (e.clientX - rect.left) / Math.max(1, rect.width) - 0.5;
        const ny = (e.clientY - rect.top) / Math.max(1, rect.height) - 0.5;
        card.style.setProperty('--tx', `${(-ny * 10).toFixed(2)}deg`);
        card.style.setProperty('--ty', `${(nx * 12).toFixed(2)}deg`);
      });
      card.addEventListener('pointerleave', () => {
        card.style.setProperty('--tx', '0deg');
        card.style.setProperty('--ty', '0deg');
      });
    }
  });
}

// ---------------- Phòng trưng bày 3D trực tiếp ngay trên Trang chủ ----------------
async function initLiveGallery() {
  const canvas = $('homeStageCanvas');
  const section = $('phong-3d');
  if (!canvas || !section) return;

  // Dữ liệu dự phòng nếu tệp JSON chưa tải kịp
  const items = {
    'TRAN-NV01': {
      tag: 'NHÂN VẬT · ĐẠI VIỆT THỜI TRẦN',
      title: 'Trần Hưng Đạo',
      desc: 'Danh tướng Quốc công Tiết chế của nhà Trần, tác giả Hịch tướng sĩ và người chỉ huy trận quyết chiến Bạch Đằng năm 1288.',
      phoneHref: '?id=TRAN-NV01',
      holoHref: '?mode=holo&ws=off&id=TRAN-NV01',
      card: { card_id: 'TRAN-NV01', type: 'NV', title: 'Trần Hưng Đạo', model: 'assets/models/TRAN-NV01.glb', credit: 'Trần Hưng Đạo – WaitingPony750, Sketchfab, CC BY 4.0' },
    },
    'TRAN-SK01': {
      tag: 'SỰ KIỆN · CHIẾN THẮNG BẠCH ĐẰNG 1288',
      title: 'Bãi cọc Bạch Đằng',
      desc: 'Mô hình cọc gỗ lim đầu vót nhọn đóng dưới lòng sông, tận dụng con nước thủy triều lên xuống để đánh tan đoàn thuyền chiến quân Nguyên.',
      phoneHref: '?id=TRAN-SK01',
      holoHref: '?mode=holo&ws=off&id=TRAN-SK01',
      card: { card_id: 'TRAN-SK01', type: 'SK', title: 'Chiến thắng Bạch Đằng', model: 'assets/models/TRAN-SK01.glb', holo_scale: 1.2, credit: 'Cọc Bạch Đằng Năm 1288 – Atlantic Truong, Sketchfab, CC BY 4.0' },
    },
    'TRAN-SK02': {
      tag: 'SỰ KIỆN · HÀO KHÍ ĐÔNG A 1285',
      title: 'Thư pháp Sát Thát (殺韃)',
      desc: 'Chiếu ảnh nền trong suốt thành tấm hologram phát sáng xoay 360° kèm vòng đế ánh sáng — giải pháp trực quan cho thẻ chưa có file 3D.',
      phoneHref: '?id=TRAN-SK02&pack=data/demo-satthat.json',
      holoHref: '?mode=holo&ws=off&pack=data/demo-satthat.json&id=TRAN-SK02',
      card: { card_id: 'TRAN-SK02', type: 'SK', title: 'Sát Thát', holo_image: 'assets/img/art/sat-that-holo.png', holo_scale: 1.15, credit: 'Thẻ và thư pháp minh họa HistoBox' },
    },
  };

  // Đồng bộ dữ liệu thật từ gói JSON sẵn có trong kho
  try {
    const [tran, satThat] = await Promise.all([
      fetch('data/tran.json').then(r => r.json()),
      fetch('data/demo-satthat.json').then(r => r.json()),
    ]);
    for (const c of [...(tran.cards || []), ...(satThat.cards || [])]) {
      if (items[c.card_id]) {
        items[c.card_id].card = { ...items[c.card_id].card, ...c };
      }
    }
  } catch (err) {
    console.warn('[HistoBox] Dùng dữ liệu trưng bày mặc định trên trang chủ:', err);
  }

  let stage = null;
  let currentId = 'TRAN-NV01';

  function updateCopy(id) {
    const item = items[id];
    if (!item) return;
    currentId = id;
    $('demoTag').textContent = item.tag;
    $('demoTitle').textContent = item.title;
    $('demoDesc').textContent = item.desc;
    $('demoCredit').textContent = item.card?.credit ? 'Nguồn mô hình: ' + item.card.credit : '';
    $('demoPhoneBtn').href = item.phoneHref;
    $('demoHoloBtn').href = item.holoHref;
    if (stage) stage.setCard(item.card);
  }

  const tabs = [...section.querySelectorAll('.h-tab')];
  tabs.forEach(tab => {
    tab.addEventListener('click', () => {
      const id = tab.dataset.demo;
      tabs.forEach(t => {
        const active = t === tab;
        t.classList.toggle('is-active', active);
        t.setAttribute('aria-selected', String(active));
      });
      updateCopy(id);
    });
  });

  updateCopy(currentId);

  // Chỉ khởi tạo WebGL Three.js khi người dùng cuộn gần tới phòng trưng bày 3D
  const mountStage = async () => {
    if (stage) return;
    const { Stage } = await import('./scene.js');
    stage = new Stage(canvas, { mode: 'orbit' });
    stage.setCard(items[currentId].card);
  };

  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(entries => {
      if (entries.some(e => e.isIntersecting)) {
        io.disconnect();
        mountStage().catch(err => console.warn('[HistoBox] Không khởi tạo được sân khấu 3D trang chủ:', err));
      }
    }, { rootMargin: '250px' });
    io.observe(section);
  } else {
    await mountStage();
  }
}
