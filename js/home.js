// home.js – Điều phối Trang chủ dự án HistoBox:
// - Hạt ánh sáng vàng đồng trên Hero, quạt thẻ 3D tương tác nghiêng theo chuột
// - Hiệu ứng cuộn từng nhịp (IntersectionObserver), thẻ lật 3D xem mặt trước/sau
// - Phòng trưng bày 3D trực tiếp (nạp lười Three.js khi cuộn tới để trang tải nhanh)

const $ = id => document.getElementById(id);
const REDUCED_MOTION = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;

export async function initHome() {
  initDongSonDrum();
  initLacFlock();
  initHomeMusic();
  initNav();
  initEmbers();
  initHeroFan();
  initReveals();
  initFlipCards();
  await initLiveGallery();
}

// ---------------- Nhạc nền chỉ phát ở Trang chủ (100% cục bộ, không ảnh hưởng Pi/điện thoại) ----------------
function initHomeMusic() {
  const btn = $('homeMusicBtn');
  const label = $('homeMusicState');
  if (!btn || !label) return;

  const MUTE_KEY = 'histobox_home_muted';
  const TARGET_VOL = 0.36;
  const audio = new Audio('assets/audio/bg-home.mp3');
  audio.loop = true;
  audio.preload = 'auto';
  audio.volume = 0;

  let fadeRaf = 0;
  let userMuted = sessionStorage.getItem(MUTE_KEY) === '1';
  let waitingUnlock = false;

  function fadeTo(target, ms = 900) {
    cancelAnimationFrame(fadeRaf);
    const startVol = audio.volume;
    const t0 = performance.now();
    const step = now => {
      const p = Math.min(1, (now - t0) / ms);
      audio.volume = startVol + (target - startVol) * p;
      if (p < 1) fadeRaf = requestAnimationFrame(step);
    };
    fadeRaf = requestAnimationFrame(step);
  }

  function setUI(playing, waiting = false) {
    btn.classList.toggle('is-playing', playing);
    btn.classList.toggle('is-waiting', waiting && !playing);
    btn.setAttribute('aria-pressed', String(playing));
    label.textContent = playing ? 'Đang phát' : (waiting ? 'Chạm để bật nhạc' : 'Đã tắt tiếng');
  }

  function clearUnlockListeners() {
    waitingUnlock = false;
    window.removeEventListener('pointerdown', onFirstGesture, true);
    window.removeEventListener('keydown', onFirstGesture, true);
    window.removeEventListener('touchstart', onFirstGesture, true);
  }

  function onFirstGesture(e) {
    if (e.target && btn.contains(e.target)) return;
    clearUnlockListeners();
    if (!userMuted) tryPlay();
  }

  async function tryPlay() {
    if (userMuted) return;
    try {
      await audio.play();
      clearUnlockListeners();
      setUI(true, false);
      fadeTo(TARGET_VOL, 900);
    } catch {
      // Trình duyệt chặn tự phát âm thanh trước thao tác đầu tiên -> mở khóa ngay khi người xem chạm/bấm
      if (!waitingUnlock) {
        waitingUnlock = true;
        setUI(false, true);
        window.addEventListener('pointerdown', onFirstGesture, { capture: true, passive: true });
        window.addEventListener('keydown', onFirstGesture, { capture: true });
        window.addEventListener('touchstart', onFirstGesture, { capture: true, passive: true });
      }
    }
  }

  btn.addEventListener('click', () => {
    if (!audio.paused) {
      userMuted = true;
      sessionStorage.setItem(MUTE_KEY, '1');
      clearUnlockListeners();
      cancelAnimationFrame(fadeRaf);
      audio.pause();
      audio.volume = 0;
      setUI(false, false);
    } else {
      userMuted = false;
      sessionStorage.removeItem(MUTE_KEY);
      tryPlay();
    }
  });

  document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
      cancelAnimationFrame(fadeRaf);
      if (!audio.paused) audio.pause();
    } else if (!userMuted && document.body.dataset.mode === 'home') {
      tryPlay();
    }
  });

  // Dừng hẳn nhạc khi rời Trang chủ sang trạm tương tác hoặc đóng tab
  window.addEventListener('pagehide', () => {
    cancelAnimationFrame(fadeRaf);
    audio.pause();
    audio.currentTime = 0;
  });

  audio.addEventListener('error', () => {
    console.warn('[HistoBox] Không tải được nhạc nền Trang chủ: assets/audio/bg-home.mp3');
    btn.hidden = true;
    clearUnlockListeners();
  });

  if (userMuted) {
    setUI(false, false);
  } else {
    setUI(false, false);
    tryPlay();
  }
}

// ---------------- Mặt Trống Đồng Đông Sơn (hoa văn Ngọc Lũ thật tách từ mô hình 3D) ----------------
function initDongSonDrum() {
  const host = $('dongSonDrum');
  if (!host) return;
  host.innerHTML = `<img class="drum-img" src="assets/img/art/trong-dong-dong-son.png" alt="" decoding="async">`;
}

// ---------------- Đàn 6 Chim Lạc Đông Sơn sải cánh bay nhẹ quanh trang ----------------
function initLacFlock() {
  const flock = $('lacFlock');
  if (!flock) return;

  const birds = [
    { top: '11%', dy: '-44px', dir: 1,  w: 196, op: 0.48, dur: '27s', delay: '-6s',  bob: '4.6s', glide: '3.2s', depth: 0.08 },
    { top: '25%', dy: '38px',  dir: -1, w: 146, op: 0.34, dur: '35s', delay: '-19s', bob: '5.4s', glide: '3.8s', depth: 0.05 },
    { top: '43%', dy: '-30px', dir: 1,  w: 172, op: 0.42, dur: '31s', delay: '-14s', bob: '4.9s', glide: '3.4s', depth: 0.07 },
    { top: '61%', dy: '48px',  dir: -1, w: 210, op: 0.52, dur: '25s', delay: '-9s',  bob: '4.4s', glide: '3.1s', depth: 0.09 },
    { top: '76%', dy: '-36px', dir: 1,  w: 136, op: 0.3,  dur: '39s', delay: '-27s', bob: '5.8s', glide: '4.1s', depth: 0.04 },
    { top: '85%', dy: '26px',  dir: -1, w: 162, op: 0.38, dur: '29s', delay: '-3s',  bob: '5.1s', glide: '3.5s', depth: 0.06 },
  ];

  flock.innerHTML = birds.map(b => `
    <div class="h-lac-track ${b.dir < 0 ? 'from-right' : ''}"
         style="--y:${b.top};--dy:${b.dy};--w:${b.w}px;--op:${b.op};--dur:${b.dur};--delay:${b.delay};--bob:${b.bob};--glide:${b.glide};--depth:${b.depth};">
      <div class="h-lac-bob">
        <img class="h-lac-img" src="assets/img/art/chim-lac.png?v=3" alt="" decoding="async">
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
