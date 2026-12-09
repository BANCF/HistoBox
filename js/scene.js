// scene.js – Sân khấu 3D: xem thường (xoay bằng chuột/tay) và hologram 4 góc nhìn
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

const TARGET_Y = 0.95;      // độ cao tâm nhìn
const MODEL_HEIGHT = 2.0;   // mọi mô hình được co về cao khoảng 2 đơn vị

export class Stage {
  /**
   * @param {HTMLCanvasElement} canvas
   * @param {{mode:'orbit'|'holo'}} opts
   */
  constructor(canvas, { mode = 'orbit' } = {}) {
    this.canvas = canvas;
    this.mode = mode;
    this.mirror = true;        // hologram: lật gương vì ảnh phản chiếu trên mica bị ngược
    this.spinSpeed = 0.45;     // rad/giây
    this._token = 0;

    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;

    this.scene = new THREE.Scene();
    this.scene.background = mode === 'holo' ? null : new THREE.Color(0x0b1220);
    if (mode === 'holo') this.renderer.autoClear = false;   // 4 góc nhìn vẽ chồng lên nhau, không xóa của nhau

    this.scene.add(new THREE.HemisphereLight(0xffffff, 0x334155, 1.1));
    const key = new THREE.DirectionalLight(0xffffff, 1.7); key.position.set(3, 5, 4); this.scene.add(key);
    const rim = new THREE.DirectionalLight(0x88ccff, 0.9); rim.position.set(-4, 2.5, -3); this.scene.add(rim);

    if (mode === 'holo') this.scene.add(new THREE.AmbientLight(0xffffff, 0.9));   // hologram cần sáng để nổi trên mica

    this.pivot = new THREE.Group();
    this.scene.add(this.pivot);

    this.cam = new THREE.PerspectiveCamera(35, 1, 0.05, 100);
    this.cam.position.set(0, 1.4, 5.6);

    if (mode === 'orbit') {
      this.controls = new OrbitControls(this.cam, canvas);
      this.controls.target.set(0, TARGET_Y, 0);
      this.controls.enableDamping = true;
      this.controls.enablePan = false;
      this.controls.autoRotate = true;
      this.controls.autoRotateSpeed = 1.4;
      this.controls.minDistance = 2.5;
      this.controls.maxDistance = 10;
    }
    this.holoCams = [0, 1, 2, 3].map(() => new THREE.PerspectiveCamera(30, 1, 0.05, 100));

    this.loader = new GLTFLoader();
    this.loader.setMeshoptDecoder(MeshoptDecoder);
    this.clock = new THREE.Clock();
    this._resize = this._resize.bind(this);
    this._loop = this._loop.bind(this);
    new ResizeObserver(this._resize).observe(canvas);
    this._resize();
    this.renderer.setAnimationLoop(this._loop);
  }

  _resize() {
    const w = this.canvas.clientWidth || 1, h = this.canvas.clientHeight || 1;
    this.renderer.setSize(w, h, false);
    this.cam.aspect = w / h;
    this.cam.updateProjectionMatrix();
  }

  /** Hiện mô hình của một thẻ (null = xóa sân khấu). Có mô hình .glb thì tải, không có thì dựng mô hình tạm. */
  async setCard(card) {
    const token = ++this._token;
    this.pivot.clear();
    this.pivot.rotation.set(0, 0, 0);
    if (!card) return;
    let obj = null;
    if (card.model) {
      try {
        const gltf = await this.loader.loadAsync(card.model);
        obj = normalize(gltf.scene);
      } catch (e) {
        console.warn('[HistoBox] Không tải được mô hình, dùng mô hình tạm:', card.model, e);
      }
    }
    if (token !== this._token) return;           // đã đổi thẻ khác trong lúc tải
    if (!obj) obj = normalize(buildPlaceholder(card));
    obj.traverse(o => { if (o.isMesh) { [].concat(o.material).forEach(m => { m.side = THREE.DoubleSide; }); } });
    // Đo bán kính chuẩn trước khi nhân holo_scale để khoảng cách camera hologram giữ mốc chuẩn,
    // giúp holo_scale phóng to / thu nhỏ mô hình thực sự thay vì bị camera tự lùi theo triệt tiêu.
    const baseSphere = new THREE.Box3().setFromObject(obj).getBoundingSphere(new THREE.Sphere());
    const holoScale = (typeof card.holo_scale === 'number' && Number.isFinite(card.holo_scale) && card.holo_scale > 0)
      ? card.holo_scale
      : 1;
    if (holoScale !== 1) obj.scale.multiplyScalar(holoScale);
    this.pivot.add(obj);
    // đo kích thước để camera hologram lùi đủ xa: mô hình rộng (bãi cọc) không lấn sang ô bên cạnh
    const scaledCenter = new THREE.Box3().setFromObject(obj).getCenter(new THREE.Vector3());
    this.fit = { r: baseSphere.radius, cy: scaledCenter.y };
    if (this.controls) {
      this.controls.target.set(0, TARGET_Y * holoScale, 0);
      this.controls.update();
    }
  }

  _loop() {
    const dt = Math.min(this.clock.getDelta(), 0.1);
    if (this.mode === 'holo') {
      this.pivot.rotation.y += dt * this.spinSpeed;
      this._renderHolo();
    } else {
      this.controls.update();
      this.renderer.render(this.scene, this.cam);
    }
  }

  // Bố cục kim tự tháp: 4 ô quanh tâm màn hình, chân mô hình luôn hướng vào tâm
  _renderHolo() {
    const r = this.renderer;
    const w = this.canvas.clientWidth, h = this.canvas.clientHeight;
    r.setScissorTest(true);
    r.setViewport(0, 0, w, h); r.setScissor(0, 0, w, h);
    r.setClearColor(0x000000, 1); r.clear(true, true, true);

    const S = Math.min(w, h);
    const gap = S * 0.12;               // ô vuông trống ở giữa, chỗ đặt đỉnh kim tự tháp
    const v = (S - gap) / 2;            // cạnh mỗi ô hình
    const cx = w / 2, cy = h / 2;
    const regions = [
      { x: cx - v / 2,       top: cy - gap / 2 - v, az: 0,             roll: 0 },            // trên
      { x: cx + gap / 2,     top: cy - v / 2,       az: Math.PI / 2,   roll: -Math.PI / 2 }, // phải
      { x: cx - v / 2,       top: cy + gap / 2,     az: Math.PI,       roll: Math.PI },      // dưới
      { x: cx - gap / 2 - v, top: cy - v / 2,       az: -Math.PI / 2,  roll: Math.PI / 2 },  // trái
    ];
    regions.forEach((g, i) => {
      const cam = this.holoCams[i];
      cam.aspect = 1; cam.fov = 30; cam.updateProjectionMatrix();
      if (this.mirror) {
        cam.projectionMatrix.elements[0] *= -1;
        cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
      }
      const fit = this.fit || { r: 1.1, cy: TARGET_Y };
      const d = Math.max(5.5, fit.r * 6.0);   // mô hình chiếm khoảng 60% ô, không lấn sang mặt kim tự tháp bên cạnh
      cam.position.set(Math.sin(g.az) * d, fit.cy + d * 0.12, Math.cos(g.az) * d);
      cam.up.set(0, 1, 0);
      cam.lookAt(0, fit.cy, 0);
      cam.rotateZ(g.roll);
      const yGl = h - (g.top + v);
      r.setViewport(g.x, yGl, v, v);
      r.setScissor(g.x, yGl, v, v);
      r.clearDepth();
      r.render(this.scene, cam);
    });
    r.setScissorTest(false);
  }
}

// Co mô hình về chiều cao chuẩn, đặt chân tại gốc tọa độ
function normalize(obj) {
  const wrap = new THREE.Group();
  wrap.add(obj);
  const box = new THREE.Box3().setFromObject(obj);
  const size = box.getSize(new THREE.Vector3());
  const s = MODEL_HEIGHT / Math.max(size.y, size.x * 0.85, size.z * 0.85, 1e-6);
  obj.scale.multiplyScalar(s);
  box.setFromObject(obj);
  const c = box.getCenter(new THREE.Vector3());
  obj.position.x -= c.x; obj.position.z -= c.z; obj.position.y -= box.min.y;
  return wrap;
}

// ---------- Mô hình tạm (khi chưa có file .glb) ----------
const M = {
  stone: () => new THREE.MeshStandardMaterial({ color: 0x8a8f98, roughness: 0.9 }),
  darkStone: () => new THREE.MeshStandardMaterial({ color: 0x5b616b, roughness: 0.95 }),
  bronze: () => new THREE.MeshStandardMaterial({ color: 0xc08a45, metalness: 0.7, roughness: 0.3 }),
  wood: () => new THREE.MeshStandardMaterial({ color: 0x7a4b2a, roughness: 0.8 }),
  tile: () => new THREE.MeshStandardMaterial({ color: 0x8c3a22, roughness: 0.7 }),
  water: () => new THREE.MeshStandardMaterial({ color: 0x2b7bbd, roughness: 0.15, metalness: 0.1, transparent: true, opacity: 0.55 }),
  mud: () => new THREE.MeshStandardMaterial({ color: 0x4a3b2a, roughness: 1 }),
  gold: () => new THREE.MeshStandardMaterial({ color: 0xf2b134, metalness: 0.8, roughness: 0.25, emissive: 0x3a2400 }),
};

function mesh(geo, mat, x = 0, y = 0, z = 0) { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); return m; }

function rand(seed) { let s = seed % 2147483647; if (s <= 0) s += 2147483646; return () => (s = s * 16807 % 2147483647) / 2147483647; }

export function buildPlaceholder(card) {
  const g = new THREE.Group();
  const kind = card.placeholder || ({ NV: 'sword', SK: 'stakes', DT: 'temple' })[card.type] || 'sword';

  if (kind === 'sword') {                       // kiếm cắm trên bệ đá
    g.add(mesh(new THREE.BoxGeometry(1.3, 0.45, 1.3), M.darkStone(), 0, 0.225, 0));
    g.add(mesh(new THREE.BoxGeometry(0.95, 0.35, 0.95), M.stone(), 0, 0.625, 0));
    g.add(mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.32, 12), M.wood(), 0, 0.96, 0));
    g.add(mesh(new THREE.SphereGeometry(0.075, 16, 12), M.gold(), 0, 0.8, 0));
    g.add(mesh(new THREE.BoxGeometry(0.55, 0.07, 0.12), M.gold(), 0, 1.15, 0));
    g.add(mesh(new THREE.BoxGeometry(0.14, 1.25, 0.035), M.bronze(), 0, 1.81, 0));
    const tip = mesh(new THREE.ConeGeometry(0.1, 0.22, 4), M.bronze(), 0, 2.54, 0);
    tip.rotation.y = Math.PI / 4; tip.scale.set(1, 1, 0.25); g.add(tip);
  } else if (kind === 'stakes') {               // bãi cọc dưới lòng sông và thuyền mắc cọc
    g.add(mesh(new THREE.BoxGeometry(3, 0.12, 2.4), M.mud(), 0, 0.06, 0));
    const rnd = rand(1288);
    for (let i = 0; i < 6; i++) for (let j = 0; j < 4; j++) {
      const x = -1.25 + i * 0.5 + (rnd() - 0.5) * 0.18, z = -0.9 + j * 0.6 + (rnd() - 0.5) * 0.18;
      const hgt = 0.8 + rnd() * 0.3;
      const s = new THREE.Group();
      s.add(mesh(new THREE.CylinderGeometry(0.045, 0.05, hgt, 8), M.wood(), 0, hgt / 2, 0));
      s.add(mesh(new THREE.ConeGeometry(0.045, 0.16, 8), M.wood(), 0, hgt + 0.08, 0));
      s.position.set(x, 0.12, z);
      s.rotation.z = (rnd() - 0.5) * 0.35; s.rotation.x = (rnd() - 0.5) * 0.2;
      g.add(s);
    }
    g.add(mesh(new THREE.BoxGeometry(3, 0.7, 2.4), M.water(), 0, 0.47, 0));
    const boat = new THREE.Group();
    boat.add(mesh(new THREE.BoxGeometry(1.1, 0.22, 0.38), M.wood(), 0, 0, 0));
    const bow = mesh(new THREE.ConeGeometry(0.19, 0.4, 4), M.wood(), 0.75, 0, 0); bow.rotation.z = -Math.PI / 2; bow.rotation.x = Math.PI / 4; boat.add(bow);
    boat.add(mesh(new THREE.BoxGeometry(0.4, 0.22, 0.3), M.tile(), -0.15, 0.22, 0));
    boat.add(mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.9, 6), M.wood(), 0.2, 0.55, 0));
    boat.position.set(0.5, 0.95, 0.2); boat.rotation.z = 0.25; boat.rotation.y = 0.5;
    g.add(boat);
  } else {                                      // cổng đền ba gian, mái hai tầng
    g.add(mesh(new THREE.BoxGeometry(2.6, 0.2, 1.3), M.stone(), 0, 0.1, 0));
    [-1.05, -0.38, 0.38, 1.05].forEach(x => [-0.4, 0.4].forEach(z => g.add(mesh(new THREE.CylinderGeometry(0.07, 0.08, 1.0, 12), M.wood(), x, 0.7, z))));
    const roof = (w, d, h, y, x = 0) => { const r = mesh(new THREE.ConeGeometry(0.71, h, 4), M.tile(), x, y, 0); r.rotation.y = Math.PI / 4; r.scale.set(w, 1, d); return r; };
    g.add(mesh(new THREE.BoxGeometry(1.0, 0.12, 1.0), M.wood(), 0, 1.25, 0));
    g.add(roof(1.9, 1.5, 0.5, 1.55));
    g.add(mesh(new THREE.BoxGeometry(0.5, 0.3, 0.5), M.wood(), 0, 1.85, 0));
    g.add(roof(1.15, 1.0, 0.4, 2.15));
    g.add(roof(1.1, 1.3, 0.35, 1.38, -1.15));
    g.add(roof(1.1, 1.3, 0.35, 1.38, 1.15));
    g.add(mesh(new THREE.SphereGeometry(0.07, 12, 10), M.gold(), 0, 2.4, 0));
  }
  return g;
}
