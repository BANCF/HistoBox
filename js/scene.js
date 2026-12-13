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

    // Ánh sáng kiểu chụp ngoài trời cho mô hình giống thật:
    // - chỉnh tông màu như máy ảnh (ACES) để vùng sáng không bị cháy trắng, màu đá, gạch tự nhiên;
    // - "bầu trời" bao quanh (môi trường): trời xanh nhạt phía trên, đất ấm phía dưới, chiếu sáng mềm mọi phía;
    // - một nguồn nắng ấm chếch xiên làm nổi khối, một đèn viền lạnh phía sau tách mô hình khỏi nền tối.
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = mode === 'holo' ? 1.25 : 1.05;
    this.scene.environment = this._taoBauTroi();

    this.scene.add(new THREE.HemisphereLight(0xdfeaff, 0x5a4a3a, 0.55));
    const key = new THREE.DirectionalLight(0xfff0dc, 2.4); key.position.set(3, 5, 4); this.scene.add(key);
    const rim = new THREE.DirectionalLight(0x9ccfff, 0.6); rim.position.set(-4, 2.5, -3); this.scene.add(rim);

    if (mode === 'holo') this.scene.add(new THREE.AmbientLight(0xffffff, 0.5));   // hologram cần sáng để nổi trên mica

    this.pivot = new THREE.Group();
    this.scene.add(this.pivot);

    // Sân khấu phụ để chiếu video dựng sẵn (holo_video): 1 tấm phẳng mang hình video, camera trực giao
    this._video = null;                       // thẻ <video> đang phát (null = không có video)
    this.onVideoEnd = null;                   // app.js có thể gắn hàm gọi khi video kết thúc
    this.vScene = new THREE.Scene();
    // Video vẽ bằng shader riêng: ở hologram, mỗi ô chỉ giữ phần nằm trong tam giác của mặt kim tự tháp
    // (giữa 2 đường chéo qua tâm màn hình) để 4 ô không chồng lên nhau khi video phủ kín khung hình.
    this.vPlane = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({
      uniforms: { map: { value: null }, uTam: { value: new THREE.Vector2() }, uO: { value: -1 } },
      vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: `uniform sampler2D map; uniform vec2 uTam; uniform int uO; varying vec2 vUv;
        void main() {
          vec2 d = gl_FragCoord.xy - uTam;            // so với tâm màn hình (gốc ở góc dưới)
          bool giu = uO < 0 || (uO == 0 && d.y > abs(d.x)) || (uO == 1 && d.x > abs(d.y))
                  || (uO == 2 && -d.y > abs(d.x)) || (uO == 3 && -d.x > abs(d.y));
          if (!giu) discard;
          gl_FragColor = texture2D(map, vUv);         // giữ nguyên màu video (không đổi hệ màu lần nữa)
        }`,
      side: THREE.DoubleSide, depthTest: false, depthWrite: false,   // hai mặt: lật gương đảo chiều mặt phẳng
    }));
    this.vScene.add(this.vPlane);
    this.vCam = new THREE.OrthographicCamera(-0.5, 0.5, 0.5, -0.5, 0.1, 10);
    this.vCam.position.set(0, 0, 5);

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
    this.texLoader = new THREE.TextureLoader();
    this._floatTarget = null;
    this._elapsed = 0;
    this.clock = new THREE.Clock();
    this._resize = this._resize.bind(this);
    this._loop = this._loop.bind(this);
    new ResizeObserver(this._resize).observe(canvas);
    this._resize();
    this.renderer.setAnimationLoop(this._loop);
  }

  // Bầu trời giả lập (không cần tải ảnh HDRI): một quả cầu lớn tô dải màu trời → chân trời → mặt đất,
  // thêm vệt sáng mặt trời; Three.js biến nó thành ánh sáng môi trường mềm cho vật liệu PBR.
  _taoBauTroi() {
    const cau = new THREE.Mesh(
      new THREE.SphereGeometry(50, 32, 16),
      new THREE.ShaderMaterial({
        side: THREE.BackSide,
        vertexShader: 'varying vec3 vH; void main(){ vH = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
        fragmentShader: `varying vec3 vH;
          void main(){
            float y = vH.y;
            vec3 troi = mix(vec3(0.80,0.86,0.95), vec3(0.42,0.58,0.85), clamp(y*1.6,0.0,1.0));
            vec3 dat  = mix(vec3(0.55,0.50,0.42), vec3(0.28,0.25,0.20), clamp(-y*2.0,0.0,1.0));
            vec3 c = y > 0.0 ? troi : dat;
            float nang = pow(max(dot(vH, normalize(vec3(0.45,0.75,0.55))),0.0), 64.0);
            gl_FragColor = vec4(c + vec3(3.0,2.7,2.3)*nang, 1.0);
          }`,
      }),
    );
    const canh = new THREE.Scene(); canh.add(cau);
    const pm = new THREE.PMREMGenerator(this.renderer);
    const tex = pm.fromScene(canh, 0.02).texture;
    pm.dispose(); cau.geometry.dispose(); cau.material.dispose();
    return tex;
  }

  _resize() {
    const w = this.canvas.clientWidth || 1, h = this.canvas.clientHeight || 1;
    this.renderer.setSize(w, h, false);
    this.cam.aspect = w / h;
    this.cam.updateProjectionMatrix();
  }

  /** Hiện mô hình hoặc ảnh chiếu hologram của một thẻ (null = xóa sân khấu).
   * Thứ tự ưu tiên: mô hình .glb → ảnh hologram/tranh (holo_image / art_image) → mô hình tạm. */
  async setCard(card) {
    const token = ++this._token;
    this.pivot.clear();
    this.pivot.rotation.set(0, 0, 0);
    this._floatTarget = null;
    // dừng chuyển động của mô hình cũ (nếu có)
    if (this._mixer) { this._mixer.stopAllAction(); this._mixer = null; }
    this._holoElev = 0.12;
    this._stopVideo();
    if (!card) return;
    // Thẻ có video dựng sẵn: chiếu video trước, mô hình vẫn tải ngầm và hiện khi video hết
    if (card.holo_video) this.playVideo(card.holo_video);
    let obj = null;
    let isFloatingImg = false;
    if (card.model) {
      try {
        const gltf = await this.loader.loadAsync(card.model);
        if (token !== this._token) return;       // đã đổi thẻ khác trong lúc tải
        obj = normalize(gltf.scene);
        // Mô hình có chuyển động dựng sẵn (vd. sa bàn trận đánh): phát tất cả các đoạn, lặp lại mãi
        if (gltf.animations && gltf.animations.length) {
          this._mixer = new THREE.AnimationMixer(gltf.scene);
          gltf.animations.forEach(clip => this._mixer.clipAction(clip).setLoop(THREE.LoopRepeat, Infinity).play());
        }
      } catch (e) {
        console.warn('[HistoBox] Không tải được mô hình, thử ảnh/mô hình tạm:', card.model, e);
      }
    }
    if (!obj && (card.holo_image || card.art_image)) {
      const imgPath = card.holo_image || card.art_image;
      try {
        const tex = await this.texLoader.loadAsync(imgPath);
        tex.colorSpace = THREE.SRGBColorSpace;
        obj = normalize(buildImageHologram(tex, Boolean(card.holo_image)));
        isFloatingImg = true;
      } catch (e) {
        console.warn('[HistoBox] Không tải được ảnh chiếu, dùng mô hình tạm:', imgPath, e);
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
    // holo_elev (tùy chọn): độ cao camera hologram, mặc định 0.12 = nhìn gần ngang.
    // Mô hình nằm bẹt như sa bàn cần nhìn chếch từ trên xuống (vd. 0.5) mới thấy mặt sông, cọc, mũi tên.
    if (typeof card.holo_elev === 'number' && Number.isFinite(card.holo_elev) && card.holo_elev >= 0) {
      this._holoElev = card.holo_elev;
    }
    this.pivot.add(obj);
    if (isFloatingImg) this._floatTarget = obj;
    // đo kích thước để camera hologram lùi đủ xa: mô hình rộng (bãi cọc) không lấn sang ô bên cạnh
    const scaledCenter = new THREE.Box3().setFromObject(obj).getCenter(new THREE.Vector3());
    this.fit = { r: baseSphere.radius, cy: scaledCenter.y };
    if (this.controls) {
      this.controls.target.set(0, TARGET_Y * holoScale, 0);
      if (typeof card.holo_elev === 'number' && card.holo_elev >= 0) {
        // sa bàn: camera màn chiếu/điện thoại cũng nhìn chếch xuống, nhắm vào giữa mô hình
        this.controls.target.set(0, this.fit.cy, 0);
        this.cam.position.set(0, this.fit.cy + 6.5 * card.holo_elev, 6.5);
        this._camNangCao = true;
      } else if (this._camNangCao) {
        this.cam.position.set(0, 1.4, 5.6);      // trả camera về vị trí chuẩn sau thẻ sa bàn
        this._camNangCao = false;
      }
      this.controls.update();
    }
  }

  _loop() {
    const dt = Math.min(this.clock.getDelta(), 0.1);
    this._elapsed += dt;
    if (this._mixer) this._mixer.update(dt);
    if (this._floatTarget) {
      this._floatTarget.position.y = Math.sin(this._elapsed * 2.1) * 0.05;
    }
    if (this._video) {
      this._renderVideo();
    } else if (this.mode === 'holo') {
      this.pivot.rotation.y += dt * this.spinSpeed;
      this._renderHolo();
    } else {
      this.controls.update();
      this.renderer.render(this.scene, this.cam);
    }
  }

  /** Chiếu video dựng sẵn (mp4, nền đen). Video tắt tiếng để trình duyệt cho tự phát;
   * tiếng thuyết minh vẫn do narrator.js phát riêng. Hết video → tự chuyển sang mô hình 3D. */
  playVideo(src) {
    this._stopVideo();
    const v = document.createElement('video');
    v.src = src; v.muted = true; v.playsInline = true; v.preload = 'auto'; v.crossOrigin = 'anonymous';
    const tex = new THREE.VideoTexture(v);
    tex.colorSpace = THREE.SRGBColorSpace;
    this.vPlane.material.uniforms.map.value = tex;
    v.addEventListener('loadedmetadata', () => { this._vAspect = (v.videoWidth || 1) / (v.videoHeight || 1); });
    v.addEventListener('ended', () => this.skipVideo());
    v.addEventListener('error', () => { console.warn('[HistoBox] Không phát được video, chuyển sang mô hình:', src); this.skipVideo(); });
    this._vAspect = 1;
    this._video = v;
    v.play().catch(e => { console.warn('[HistoBox] Trình duyệt chặn tự phát video:', e); this.skipVideo(); });
  }

  /** Bỏ qua video (hoặc video đã hết): quay về mô hình 3D */
  skipVideo() {
    if (!this._video) return;
    this._stopVideo();
    if (this.onVideoEnd) this.onVideoEnd();
  }

  get videoPlaying() { return Boolean(this._video); }

  _stopVideo() {
    const v = this._video;
    if (!v) return;
    this._video = null;
    v.pause(); v.removeAttribute('src'); v.load();
    const u = this.vPlane.material.uniforms.map;
    if (u.value) { u.value.dispose(); u.value = null; }
  }

  // Vẽ video: màn thường = 1 khung giữa màn hình; hologram = 4 ô quanh tâm như mô hình 3D
  _renderVideo() {
    const r = this.renderer;
    const w = this.canvas.clientWidth, h = this.canvas.clientHeight;
    const a = this._vAspect || 1;
    this.vPlane.scale.set(a >= 1 ? 1 : a, a >= 1 ? 1 / a : 1, 1);
    r.setScissorTest(true);
    r.setViewport(0, 0, w, h); r.setScissor(0, 0, w, h);
    r.setClearColor(0x000000, 1); r.clear(true, true, true);
    const pr = r.getPixelRatio();
    this.vPlane.material.uniforms.uTam.value.set(w / 2 * pr, h / 2 * pr);
    const ve = (x, yGl, cw, ch, roll, lat, o) => {
      this.vPlane.material.uniforms.uO.value = o;   // ô số mấy (0 trên, 1 phải, 2 dưới, 3 trái; -1 = không cắt)
      const k = cw / ch;                        // giữ đúng tỉ lệ khung hình
      this.vCam.left = -0.5 * Math.max(1, k); this.vCam.right = 0.5 * Math.max(1, k);
      this.vCam.top = 0.5 * Math.max(1, 1 / k); this.vCam.bottom = -0.5 * Math.max(1, 1 / k);
      this.vCam.updateProjectionMatrix();
      if (lat) { this.vCam.projectionMatrix.elements[0] *= -1; this.vCam.projectionMatrixInverse.copy(this.vCam.projectionMatrix).invert(); }
      this.vCam.rotation.set(0, 0, 0); this.vCam.rotateZ(roll);
      r.setViewport(x, yGl, cw, ch); r.setScissor(x, yGl, cw, ch);
      r.render(this.vScene, this.vCam);
    };
    if (this.mode === 'holo') {
      this._holoRegions(w, h).forEach((g, i) => ve(g.x, h - (g.top + g.v), g.v, g.v, g.roll, this.mirror, i));
    } else {
      ve(0, 0, w, h, 0, false, -1);
    }
    r.setScissorTest(false);
  }

  // 4 ô quanh tâm màn hình (dùng chung cho mô hình 3D và video)
  _holoRegions(w, h) {
    const S = Math.min(w, h);
    const gap = S * 0.12;               // ô vuông trống ở giữa, chỗ đặt đỉnh kim tự tháp
    const v = (S - gap) / 2;            // cạnh mỗi ô hình
    const cx = w / 2, cy = h / 2;
    return [
      { x: cx - v / 2,       top: cy - gap / 2 - v, az: 0,             roll: 0,            v }, // trên
      { x: cx + gap / 2,     top: cy - v / 2,       az: Math.PI / 2,   roll: -Math.PI / 2, v }, // phải
      { x: cx - v / 2,       top: cy + gap / 2,     az: Math.PI,       roll: Math.PI,      v }, // dưới
      { x: cx - gap / 2 - v, top: cy - v / 2,       az: -Math.PI / 2,  roll: Math.PI / 2,  v }, // trái
    ];
  }

  // Bố cục kim tự tháp: 4 ô quanh tâm màn hình, chân mô hình luôn hướng vào tâm
  _renderHolo() {
    const r = this.renderer;
    const w = this.canvas.clientWidth, h = this.canvas.clientHeight;
    r.setScissorTest(true);
    r.setViewport(0, 0, w, h); r.setScissor(0, 0, w, h);
    r.setClearColor(0x000000, 1); r.clear(true, true, true);

    const regions = this._holoRegions(w, h);
    const v = regions[0].v;
    regions.forEach((g, i) => {
      const cam = this.holoCams[i];
      cam.aspect = 1; cam.fov = 30; cam.updateProjectionMatrix();
      if (this.mirror) {
        cam.projectionMatrix.elements[0] *= -1;
        cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
      }
      const fit = this.fit || { r: 1.1, cy: TARGET_Y };
      const d = Math.max(5.5, fit.r * 6.0);   // mô hình chiếm khoảng 60% ô, không lấn sang mặt kim tự tháp bên cạnh
      const el = this._holoElev ?? 0.12;
      cam.position.set(Math.sin(g.az) * d, fit.cy + d * el, Math.cos(g.az) * d);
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

// ---------- Chiếu ảnh 2D / thư pháp dạng tấm hologram phát sáng 3D ----------
function buildImageHologram(tex, isTransparentHolo) {
  const g = new THREE.Group();
  const img = tex.image || { width: 512, height: 512 };
  const aspect = (img.width || 1) / (img.height || 1);
  const h = 1.9;
  const w = Math.min(2.4, Math.max(0.85, h * aspect));

  // Mặt chính phát sáng đều hai mặt (MeshBasicMaterial giữ nguyên độ sáng rực trên mica)
  const mainMat = new THREE.MeshBasicMaterial({
    map: tex,
    transparent: true,
    side: THREE.DoubleSide,
    depthWrite: !isTransparentHolo,
  });
  const mainPlane = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mainMat);
  mainPlane.position.y = h / 2 + 0.22;
  g.add(mainPlane);

  if (isTransparentHolo) {
    // Hai lớp hào quang lệch chiều sâu nhẹ giúp hình có cảm giác nổi khối khi xoay 360°
    const glowMat = new THREE.MeshBasicMaterial({
      map: tex,
      transparent: true,
      opacity: 0.26,
      color: 0xffb347,
      blending: THREE.AdditiveBlending,
      side: THREE.DoubleSide,
      depthWrite: false,
    });
    const backLayer = new THREE.Mesh(new THREE.PlaneGeometry(w * 1.03, h * 1.03), glowMat);
    backLayer.position.set(0, h / 2 + 0.22, -0.045);
    const frontLayer = new THREE.Mesh(new THREE.PlaneGeometry(w * 1.03, h * 1.03), glowMat);
    frontLayer.position.set(0, h / 2 + 0.22, 0.045);
    g.add(backLayer, frontLayer);
  } else {
    // Khung viền ánh vàng đồng cho tranh minh họa 2D
    const borderGeo = new THREE.EdgesGeometry(new THREE.BoxGeometry(w + 0.06, h + 0.06, 0.03));
    const borderMat = new THREE.LineBasicMaterial({ color: 0xf59e0b });
    const frame = new THREE.LineSegments(borderGeo, borderMat);
    frame.position.y = h / 2 + 0.22;
    g.add(frame);
  }

  // Vòng sáng đế chiếu hologram phía dưới
  const ring1 = new THREE.Mesh(
    new THREE.RingGeometry(0.42, 0.47, 48),
    new THREE.MeshBasicMaterial({ color: 0xf59e0b, transparent: true, opacity: 0.72, side: THREE.DoubleSide })
  );
  ring1.rotation.x = -Math.PI / 2;
  ring1.position.y = 0.04;
  const ring2 = new THREE.Mesh(
    new THREE.RingGeometry(0.62, 0.65, 48),
    new THREE.MeshBasicMaterial({ color: 0x06b6d4, transparent: true, opacity: 0.45, side: THREE.DoubleSide })
  );
  ring2.rotation.x = -Math.PI / 2;
  ring2.position.y = 0.02;
  g.add(ring1, ring2);

  return g;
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
