// home.js – Điều phối Trang chủ dự án HistoBox:
// - Hạt ánh sáng vàng đồng trên Hero, quạt thẻ 3D tương tác nghiêng theo chuột
// - Hiệu ứng cuộn từng nhịp (IntersectionObserver), thẻ lật 3D xem mặt trước/sau
// - Phòng trưng bày 3D trực tiếp (nạp lười Three.js khi cuộn tới để trang tải nhanh)

const $ = id => document.getElementById(id);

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
  if (!btn) return;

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
      // Mốc rAF có thể sớm hơn t0 vài ms → kẹp p và âm lượng trong [0, 1] để không lỗi
      const p = Math.max(0, Math.min(1, (now - t0) / ms));
      audio.volume = Math.max(0, Math.min(1, startVol + (target - startVol) * p));
      if (p < 1) fadeRaf = requestAnimationFrame(step);
    };
    fadeRaf = requestAnimationFrame(step);
  }

  function setUI(playing, waiting = false) {
    btn.classList.toggle('is-playing', playing);
    btn.classList.toggle('is-waiting', waiting && !playing);
    btn.setAttribute('aria-pressed', String(playing));
    const statusText = playing
      ? 'Đang phát nhạc nền Hào khí Việt Nam – bấm để tắt'
      : (waiting
        ? 'Chạm để bật nhạc nền Hào khí Việt Nam'
        : 'Nhạc nền Hào khí Việt Nam đang tắt – bấm để bật');
    btn.setAttribute('aria-label', statusText);
    btn.title = statusText;
  }

  // Ẩn nút nhạc khi cuộn tới chân trang để không che nội dung cuối trang
  const footer = document.querySelector('#home .h-footer');
  if (footer && 'IntersectionObserver' in window) {
    const footerIo = new IntersectionObserver(entries => {
      const overFooter = entries.some(e => e.isIntersecting);
      btn.classList.toggle('is-over-footer', overFooter);
    }, { threshold: 0.01 });
    footerIo.observe(footer);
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
  host.innerHTML = `<img class="drum-img" src="assets/img/art/trong-dong-dong-son.webp" alt="" decoding="async">`;
}

// ---------------- Đàn 7 Chim Lạc Đông Sơn sải cánh bay nhẹ phía sau lớp nội dung (3 con dưới 720 px) ----------------
function initLacFlock() {
  const flock = $('lacFlock');
  if (!flock) return;

  // 3 con đầu hiển thị trên cả điện thoại; 4 con sau chỉ hiện trên màn hình lớn (> 720 px)
  const birds = [
    { top: '13%', dy: '-36px', dir: 1,  w: 156, op: 0.28, dur: '31s', delay: '-5s',  bob: '4.8s', glide: '3.4s', depth: 0.06 },
    { top: '44%', dy: '30px',  dir: -1, w: 124, op: 0.24, dur: '37s', delay: '-17s', bob: '5.4s', glide: '3.8s', depth: 0.04 },
    { top: '76%', dy: '-26px', dir: 1,  w: 140, op: 0.26, dur: '34s', delay: '-11s', bob: '5.0s', glide: '3.5s', depth: 0.05 },
    { top: '26%', dy: '26px',  dir: -1, w: 96,  op: 0.22, dur: '42s', delay: '-29s', bob: '5.8s', glide: '4.1s', depth: 0.03 },
    { top: '57%', dy: '-32px', dir: 1,  w: 172, op: 0.30, dur: '28s', delay: '-21s', bob: '4.5s', glide: '3.2s', depth: 0.07 },
    { top: '89%', dy: '20px',  dir: -1, w: 108, op: 0.23, dur: '40s', delay: '-8s',  bob: '5.6s', glide: '3.9s', depth: 0.04 },
    { top: '7%',  dy: '22px',  dir: -1, w: 88,  op: 0.22, dur: '45s', delay: '-33s', bob: '6.0s', glide: '4.2s', depth: 0.03 },
  ];

  flock.innerHTML = birds.map(b => `
    <div class="h-lac-track ${b.dir < 0 ? 'from-right' : ''}"
         style="--y:${b.top};--dy:${b.dy};--w:${b.w}px;--op:${b.op};--dur:${b.dur};--delay:${b.delay};--bob:${b.bob};--glide:${b.glide};--depth:${b.depth};">
      <div class="h-lac-bob">
        <img class="h-lac-img" src="assets/img/art/chim-lac.png?v=3" alt="" decoding="async">
      </div>
    </div>
  `).join('');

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

// ---------------- Thanh điều hướng cố định, menu điện thoại & đánh dấu mục đang xem ----------------
function initNav() {
  const nav = $('homeNav');
  if (!nav) return;

  const onScroll = () => nav.classList.toggle('is-scrolled', window.scrollY > 24);
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  const links = [...nav.querySelectorAll('.h-nav-links a')];
  const toggleBtn = $('homeNavToggle');

  // Nút menu ☰ dưới 1040 px: bấm mở/đóng tấm danh sách liên kết, đóng khi chọn mục, bấm ra ngoài hoặc nhấn Esc
  if (toggleBtn) {
    const icon = toggleBtn.querySelector('span');
    let menuOpen = false;

    const setMenuOpen = (open, returnFocus = false) => {
      if (menuOpen === open) return;
      menuOpen = open;
      nav.classList.toggle('is-menu-open', open);
      toggleBtn.setAttribute('aria-expanded', String(open));
      toggleBtn.setAttribute('aria-label', open ? 'Đóng danh mục điều hướng' : 'Mở danh mục điều hướng');
      if (icon) icon.textContent = open ? '✕' : '☰';
      if (!open && returnFocus) toggleBtn.focus();
    };

    toggleBtn.addEventListener('click', () => setMenuOpen(!menuOpen));
    links.forEach(a => a.addEventListener('click', () => setMenuOpen(false)));

    document.addEventListener('pointerdown', e => {
      if (menuOpen && !nav.contains(e.target)) setMenuOpen(false);
    });
    window.addEventListener('keydown', e => {
      if (e.key === 'Escape' && menuOpen) setMenuOpen(false, true);
    });

    // Tự đóng menu nếu xoay ngang hoặc mở rộng cửa sổ vượt 1040 px
    const mq = window.matchMedia('(max-width: 1040px)');
    const onMqChange = e => { if (!e.matches && menuOpen) setMenuOpen(false); };
    if (mq.addEventListener) mq.addEventListener('change', onMqChange);
    else if (mq.addListener) mq.addListener(onMqChange);
  }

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
  if (!canvas) return;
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

// ---------------- Hiệu ứng xuất hiện khi cuộn tới từng khối ----------------
function initReveals() {
  const nodes = [...document.querySelectorAll('[data-reveal]')];
  if (!nodes.length) return;
  if (!('IntersectionObserver' in window)) {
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
  });
}

// ---------------- Phòng trưng bày 3D trực tiếp ngay trên Trang chủ ----------------
// 6 gói thẻ chính thức dùng chung với Web App (js/app.js)
const GALLERY_PACKS = [
  'data/tran.json',
  'data/thang-long.json',
  'data/dong-son.json',
  'data/dien-bien-phu.json',
  'data/ho-chi-minh.json',
  'data/hau-le.json',
];
const TYPE_LABEL = {
  NV: 'NHÂN VẬT',
  SK: 'SỰ KIỆN',
  DT: 'DI SẢN',
  DD: 'ĐỊA DANH',
  TD: 'TRIỀU ĐẠI',
  TP: 'TÁC PHẨM',
};
const HINT_DEFAULT = 'Kéo để xoay 360° · Bấm vào khung hoặc giữ Ctrl + cuộn để phóng to';
const HINT_ACTIVE = 'Đang bật phóng to bằng cuộn chuột · Bấm ra ngoài để cuộn trang';

async function initLiveGallery() {
  const canvas = $('homeStageCanvas');
  const iframe = $('homeStageIframe');
  const stageBox = $('homeStageBox') || canvas?.parentElement;
  const stageHint = $('homeStageHint');
  const section = $('phong-3d');
  if (!canvas || !stageBox || !section) return;

  // Dữ liệu dự phòng nếu tệp JSON chưa tải kịp (mô tả chỉ tả hình dáng, chất liệu mô hình 3D)
  const items = {
    'TRAN-NV01': {
      tag: 'NHÂN VẬT · ĐẠI VIỆT THỜI TRẦN',
      desc: 'Mô hình nhân vật 3D toàn thân dựng minh họa, khoác giáp phiến kim loại xám tối bên ngoài áo bào đỏ sẫm viền hoa văn vàng đồng và mũ trụ có chóp đỏ.',
      card: {
        card_id: 'TRAN-NV01',
        type: 'NV',
        title: 'Trần Hưng Đạo',
        model: 'assets/models/TRAN-NV01.glb',
        credit: 'Trần Hưng Đạo – WaitingPony750, Sketchfab, CC BY 4.0',
      },
    },
    'TRAN-SK01': {
      tag: 'SỰ KIỆN · ĐẠI VIỆT THỜI TRẦN',
      desc: 'Sa bàn 3D dựng khúc sông với hai bờ đất, bãi cọc gỗ đầu nhọn và các thuyền buồm; có hoạt cảnh mực nước lên xuống làm lộ bãi cọc, bề mặt nướng từ ảnh vật liệu thật.',
      card: {
        card_id: 'TRAN-SK01',
        type: 'SK',
        title: 'Chiến thắng Bạch Đằng',
        model: 'assets/models/nguon/_blender/sa-ban-bach-dang-nhe.glb',
        holo_elev: 0.5,
        holo_scale: 1.8,
        credit: 'Nhóm HistoBox tự dựng bằng Blender; nền sông © OpenStreetMap (ODbL)',
      },
    },
    'TRAN-SK02': {
      tag: 'SỰ KIỆN · ĐẠI VIỆT THỜI TRẦN',
      desc: 'Mô hình cánh tay dựng từ bản quét cơ thể người thật để da, gân và tỉ lệ giống thật, thêm hai chữ mực chàm, ống tay áo vải nâu và đế gỗ.',
      card: {
        card_id: 'TRAN-SK02',
        type: 'SK',
        title: 'Sát Thát',
        model: 'assets/models/nguon/_blender/canh-tay-sat-that.glb',
        holo_elev: 0.15,
        holo_scale: 1.5,
        credit: 'Cánh tay từ bản quét "Generic Man" – Scanlab Photogrammetry Inc. (Sketchfab, CC BY 4.0), nhóm HistoBox chỉnh màu da, thêm hình xăm, ống tay áo, đế gỗ',
      },
    },
    'TRAN-DT02': {
      tag: 'DI SẢN · ĐẠI VIỆT THỜI TRẦN',
      desc: 'Mô hình lá cờ vải lụa đỏ thêu sáu chữ vàng gắn trên cán gỗ và đế đá phủ rêu, có chuyển động sóng vải bay phấp phới lặp liền mạch.',
      card: {
        card_id: 'TRAN-DT02',
        type: 'DT',
        title: 'Lá cờ thêu sáu chữ vàng',
        model: 'assets/models/nguon/_blender/co-sau-chu-vang.glb',
        holo_elev: 0.2,
        holo_scale: 1.4,
        credit: 'Nhóm HistoBox tự dựng bằng Blender; vân vải, gỗ, đá Poly Haven (CC0)',
      },
    },
    'TRAN-DT03': {
      tag: 'DI SẢN · ĐẠI VIỆT THỜI TRẦN',
      desc: 'Mô hình kiến trúc tháp 14 tầng gồm bệ và tầng đáy bằng đá xám chạm cánh sen, 13 tầng trên bằng gạch xám phong hóa trổ bốn cửa vòm mỗi tầng, đặt giữa sân vuông có lan can đá.',
      card: {
        card_id: 'TRAN-DT03',
        type: 'DT',
        title: 'Tháp Phổ Minh',
        model: 'assets/models/nguon/_blender/thap-pho-minh.glb',
        credit: 'Nhóm HistoBox tự dựng bằng Blender, theo ảnh và tư liệu công khai',
      },
    },
    'TL-DD01': {
      tag: 'ĐỊA DANH · KINH THÀNH THĂNG LONG',
      desc: 'Mô hình cổng thành hình chữ U gồm năm vòm cổng cuốn trên tường gạch vồ xám nâu, phía trên là lầu tường vàng hai tầng tám mái lợp ngói nâu đỏ.',
      card: {
        card_id: 'TL-DD01',
        type: 'DD',
        title: 'Đoan Môn',
        model: 'assets/models/nguon/_blender/doan-mon.glb',
        holo_elev: 0.4,
        holo_scale: 1.5,
        credit: 'Nhóm HistoBox tự dựng bằng Blender, theo ảnh và tư liệu công khai',
      },
    },
    'DS-DT01': {
      tag: 'DI SẢN · VĂN HÓA ĐÔNG SƠN',
      desc: 'Mô hình trống đồng dáng loe miệng – thắt eo – choãi chân, chạm nổi hoa văn hình học trên mặt và thân trống, bề mặt xử lý màu đồng thau sẫm điểm gỉ đồng xanh.',
      card: {
        card_id: 'DS-DT01',
        type: 'DT',
        title: 'Trống đồng Đông Sơn',
        model: 'assets/models/nguon/trong-dong-dong-son-nen.glb',
        holo_elev: 0.45,
        holo_scale: 1.4,
        credit: '"Trống đồng Đông Sơn - Việt Nam" – ndnguyen3d, Sketchfab, CC BY 4.0; nhóm HistoBox tô lại màu đồng và gỉ',
      },
    },
    'DB-DD01': {
      tag: 'ĐỊA DANH · CHIẾN DỊCH ĐIỆN BIÊN PHỦ',
      desc: 'Mô hình cụm lán mái tranh vách liếp nứa đặt trên nền đất bậc thang, kết hợp tảng đá rêu, cửa hầm, thân cây và tán lá phủ vân vật liệu ảnh thật.',
      card: {
        card_id: 'DB-DD01',
        type: 'DD',
        title: 'Lán Mường Phăng',
        model: 'assets/models/nguon/_blender/lan-muong-phang.glb',
        holo_elev: 0.35,
        holo_scale: 1.6,
        credit: 'Nhóm HistoBox tự dựng bằng Blender, theo ảnh và tư liệu công khai; vân vật liệu Poly Haven (CC0)',
      },
    },
    'HCM-NV01': {
      tag: 'NHÂN VẬT · CHỦ TỊCH HỒ CHÍ MINH',
      desc: 'Mô hình quét ảnh thật tượng đồng bán thân đặt trên bệ cao, có tấm bia bên cạnh; bề mặt đồng tối màu giữ nguyên khối điêu khắc và độ bóng kim loại.',
      card: {
        card_id: 'HCM-NV01',
        type: 'NV',
        title: 'Chủ tịch Hồ Chí Minh',
        model: 'assets/models/nguon/tuong-bac-ho-nen.glb',
        credit: 'President Ho Chi Minh Statue – Mr. Mushi, Sketchfab, CC BY-NC-SA 4.0 (chỉ dùng minh họa, phi thương mại)',
      },
    },
    'HL-NV01': {
      tag: 'NHÂN VẬT · KHỞI NGHĨA LAM SƠN – NHÀ HẬU LÊ',
      desc: 'Mô hình nhân vật 3D toàn thân dựng minh họa: áo giáp vảy xanh lam khoác ngoài vạt áo vàng, khăn vấn vàng cam, áo choàng cam, tay cầm thanh kiếm ánh vàng.',
      card: {
        card_id: 'HL-NV01',
        type: 'NV',
        title: 'Lê Lợi',
        model: 'assets/models/HL-NV01.glb',
        credit: 'Lê Thái Tổ – mô hình 3D do thầy giáo đồng hành của đội HistoBox tự dựng (Blender)',
      },
    },
    'HL-SK01': {
      tag: 'SỰ KIỆN · KHỞI NGHĨA LAM SƠN – NHÀ HẬU LÊ',
      desc: 'Sa bàn 3D tương tác chiến dịch Chi Lăng – Xương Giang: núi đá vôi, khe ải, đồn lũy và hai đạo quân diễn lại theo 5 giai đoạn, có thuyết minh và tên địa danh. Kéo để xoay, hoặc mở toàn màn hình.',
      card: {
        card_id: 'HL-SK01',
        type: 'SK',
        title: 'Trận Chi Lăng',
        art_image: 'assets/img/art/HL-SK01.webp',
        holo_image: 'assets/img/art/HL-SK01.webp',
        scene_page: 'trung-bay/chi-lang/index.html',
        credit: 'Sa bàn 3D Chi Lăng – Xương Giang do thầy giáo đồng hành của đội HistoBox dựng (three.js), theo lược đồ của Bảo tàng Lịch sử',
      },
    },
  };

  let stage = null;
  let currentId = 'TRAN-NV01';
  let zoomActive = false;

  // Đồng bộ dữ liệu thẻ thật (model, holo_scale, holo_elev, scene_page, credit, title, type) từ 6 gói JSON
  const syncPacks = async () => {
    const ketQua = await Promise.allSettled(
      GALLERY_PACKS.map(path => fetch(path).then(r => {
        if (!r.ok) throw new Error(`${path}: HTTP ${r.status}`);
        return r.json();
      }))
    );
    for (const kq of ketQua) {
      if (kq.status !== 'fulfilled') {
        console.warn('[HistoBox] Không nạp được gói thẻ trưng bày:', kq.reason);
        continue;
      }
      const pack = kq.value;
      for (const c of pack.cards || []) {
        const item = items[c.card_id];
        if (!item) continue;
        const nextCard = { ...item.card };
        for (const field of ['model', 'holo_scale', 'holo_elev', 'credit', 'title', 'type', 'scene_page', 'art_image', 'holo_image']) {
          if (c[field] !== undefined) nextCard[field] = c[field];
        }
        item.card = nextCard;
        const typeText = TYPE_LABEL[nextCard.type] || nextCard.type || '';
        const packText = (pack.title || '').toUpperCase();
        if (typeText && packText) item.tag = `${typeText} · ${packText}`;
      }
    }
  };

  // Kiểm soát phóng to bằng bánh xe chuột: mặc định tắt để không chặn cuộn trang,
  // chỉ bật khi người xem giữ Ctrl + cuộn hoặc sau khi bấm vào khung 3D
  function applyZoomState() {
    stageBox.classList.toggle('is-zoom-active', zoomActive);
    if (stageHint) stageHint.textContent = zoomActive ? HINT_ACTIVE : HINT_DEFAULT;
    if (stage?.controls) {
      stage.controls.enableZoom = zoomActive;
      // Cho phép vuốt dọc cuộn trang trên điện thoại khi chưa bấm kích hoạt khung 3D
      canvas.style.touchAction = zoomActive ? 'none' : 'pan-y';
    }
  }

  function setZoomActive(active) {
    if (zoomActive === active) return;
    zoomActive = active;
    applyZoomState();
  }

  // Chuột bấm (hoặc kéo xoay) vào khung 3D sẽ bật chế độ phóng to bằng cuộn chuột
  stageBox.addEventListener('pointerdown', e => {
    if (items[currentId]?.card?.scene_page) return;
    if (e.pointerType !== 'touch') setZoomActive(true);
  });
  // Trên màn hình cảm ứng chỉ bật khi chạm dứt khoát (click), tránh cản vuốt cuộn trang
  stageBox.addEventListener('click', () => {
    if (items[currentId]?.card?.scene_page) return;
    setZoomActive(true);
  });

  // Bấm ra ngoài khung, nhấn Esc hoặc cuộn trang sẽ tắt phóng to để trả lại cuộn trang tự nhiên
  document.addEventListener('pointerdown', e => {
    if (zoomActive && !stageBox.contains(e.target)) setZoomActive(false);
  });
  window.addEventListener('keydown', e => {
    if (e.key === 'Escape' && zoomActive) setZoomActive(false);
  });
  window.addEventListener('scroll', () => {
    if (zoomActive) setZoomActive(false);
  }, { passive: true });
  window.addEventListener('blur', () => {
    if (zoomActive) setZoomActive(false);
  });

  // Pha capture chạy trước OrbitControls trên canvas: tạm bật enableZoom khi giữ Ctrl + cuộn
  stageBox.addEventListener('wheel', e => {
    if (!stage?.controls) return;
    stage.controls.enableZoom = zoomActive || e.ctrlKey;
  }, { capture: true, passive: true });
  // Pha bubble chạy sau OrbitControls: trả enableZoom về trạng thái zoomActive
  stageBox.addEventListener('wheel', () => {
    if (!stage?.controls) return;
    stage.controls.enableZoom = zoomActive;
  }, { passive: true });

  function renderCopy(id) {
    const item = items[id];
    if (!item) return;
    const scenePage = item.card?.scene_page || '';
    $('demoTag').textContent = item.tag;
    $('demoTitle').textContent = item.card?.title || '';
    $('demoDesc').textContent = item.desc;
    $('demoCredit').textContent = item.card?.credit ? 'Nguồn mô hình: ' + item.card.credit : '';
    const sceneBtn = $('demoSceneBtn');
    const phoneBtn = $('demoPhoneBtn');
    if (sceneBtn) {
      sceneBtn.hidden = !scenePage;
      if (scenePage) sceneBtn.href = scenePage;
    }
    if (phoneBtn) {
      phoneBtn.href = `?id=${encodeURIComponent(id)}`;
      phoneBtn.classList.toggle('h-btn-gold', !scenePage);
      phoneBtn.classList.toggle('h-btn-ghost', Boolean(scenePage));
    }
    $('demoHoloBtn').href = `?mode=holo&ws=off&id=${encodeURIComponent(id)}`;
  }

  function updateCopy(id) {
    const item = items[id];
    if (!item) return;
    currentId = id;
    renderCopy(id);
    const scenePage = item.card?.scene_page || '';
    if (scenePage && iframe) {
      // Ẩn canvas, chỉ gán src lần đầu chọn để không tải trang sa bàn (~9 MB) sớm
      setZoomActive(false);
      canvas.hidden = true;
      if (stageHint) stageHint.hidden = true;
      if (iframe.dataset.loadedSrc !== scenePage) {
        iframe.src = scenePage;
        iframe.dataset.loadedSrc = scenePage;
      }
      iframe.hidden = false;
      if (stage) stage.setCard(null);
    } else {
      // Rời tab sa bàn: gỡ hẳn trang trong iframe (giải phóng bộ nhớ, dừng vòng lặp WebGL trên Pi 4) và hiện lại canvas
      if (iframe && iframe.dataset.loadedSrc) {
        iframe.hidden = true;
        iframe.src = 'about:blank';
        delete iframe.dataset.loadedSrc;
      }
      canvas.hidden = false;
      if (stageHint) stageHint.hidden = false;
      if (stage) stage.setCard(item.card);
    }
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

  // Cập nhật ngay từ dữ liệu dự phòng, sau đó đồng bộ lại khi 6 gói JSON nạp xong
  renderCopy(currentId);
  const packsReady = syncPacks().then(() => renderCopy(currentId));

  // Chỉ khởi tạo WebGL Three.js khi người dùng cuộn gần tới phòng trưng bày 3D
  const mountStage = async () => {
    if (stage) return;
    await packsReady;
    const { Stage } = await import('./scene.js');
    stage = new Stage(canvas, { mode: 'orbit' });
    applyZoomState();
    if (!items[currentId]?.card?.scene_page) {
      stage.setCard(items[currentId].card);
    }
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
