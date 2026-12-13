# lay_dia_hinh_bach_dang.py – Trích địa hình THẬT vùng trận Bạch Đằng 1288 từ dữ liệu OpenStreetMap
#
# Chạy:  python tools/blender/lay_dia_hinh_bach_dang.py <osm.json> <thu_muc_ra> [so_do_bo_cuc.png]
#   <osm.json>  : dữ liệu tải từ Overpass API (sông, mặt nước, núi, di tích) – lưu ở assets/models/nguon/_osm/
#   Ra          : bach-dang-nuoc.png (mặt nạ sông: trắng = nước), bach-dang-moc.json (núi, bãi cọc, địa danh)
#   Tùy chọn    : sơ đồ bố cục nhìn từ trên có các cánh quân để giáo viên Lịch sử duyệt
#
# Dữ liệu bản đồ © những người đóng góp OpenStreetMap, giấy phép ODbL. Đây là bản đồ HIỆN ĐẠI:
# năm 1288 bờ sông, bãi bồi có thể khác (đồng Vạn Muối, đồng Má Ngựa nay là ruộng, xưa là cửa sông).
import json
import math
import sys
from playwright.sync_api import sync_playwright

NAM, BAC, TAY, DONG = 20.835, 20.985, 106.70, 106.86          # khung vùng trận đánh
K = math.cos(math.radians((NAM + BAC) / 2))
RONG_M = (DONG - TAY) * 111320 * K                               # bề ngang thật (mét)
CAO_M = (BAC - NAM) * 110570                                     # bề dọc thật (mét)
PX = 1024                                                        # độ phân giải mặt nạ (cạnh ngang)
PY = round(PX * CAO_M / RONG_M)

# Các sông giữ lại (bỏ ao, đầm nuôi trồng hiện đại) và bề rộng vẽ thêm theo đường tim sông (mét)
SONG = {'Sông Bạch Đằng': 500, 'Sông Đá Bạc': 300, 'Sông Giá': 150, 'Sông Chanh': 250, 'Sông Rút': 110}

# Điểm mốc theo nguồn (vĩ độ, kinh độ). nguon: chỗ lấy tọa độ
MOC_THEM = [
    dict(ten='Bãi cọc đồng Vạn Muối', loai='bai_coc', lat=20.92459, lon=106.79181,
         nguon='Wikipedia tiếng Việt (tọa độ); cửa sông Rút – BTLSQG'),
    dict(ten='Bãi cọc đồng Má Ngựa', loai='bai_coc', lat=20.9156, lon=106.7918,
         nguon='ƯỚC LƯỢNG: "cách Vạn Muối khoảng 1 km về phía Nam", cửa sông Kênh – BTLSQG, BQL Vịnh Hạ Long'),
]


def to_px(lat, lon):
    return ((lon - TAY) / (DONG - TAY) * PX, (BAC - lat) / (BAC - NAM) * PY)


def noi_vong(doan):
    """Nối các đoạn biên (way) của một vùng nước thành vòng khép kín."""
    doan = [list(g) for g in doan]
    vong = []
    khoa = lambda g: (round(g['lat'], 7), round(g['lon'], 7))
    while doan:
        cur = doan.pop(0)
        doi = True
        while doi and khoa(cur[0]) != khoa(cur[-1]):
            doi = False
            for i, g in enumerate(doan):
                if khoa(g[0]) == khoa(cur[-1]):
                    cur += g[1:]; doan.pop(i); doi = True; break
                if khoa(g[-1]) == khoa(cur[-1]):
                    cur += g[::-1][1:]; doan.pop(i); doi = True; break
        vong.append(cur)
    return vong


def doc_osm(duong_dan):
    d = json.load(open(duong_dan, encoding='utf-8'))
    vung, duong, moc = [], [], []
    for e in d['elements']:
        t = e.get('tags', {})
        ten = t.get('name', '')
        if e['type'] == 'relation' and t.get('natural') == 'water' and ten in SONG:
            for vai in ('outer', 'inner'):
                for v in noi_vong([m['geometry'] for m in e.get('members', []) if m.get('role') == vai and 'geometry' in m]):
                    vung.append(dict(vai=vai, diem=[to_px(p['lat'], p['lon']) for p in v]))
        elif e['type'] == 'way' and t.get('waterway') == 'river' and ten in SONG:
            m_px = SONG[ten] / RONG_M * PX
            duong.append(dict(ten=ten, rong=m_px, diem=[to_px(p['lat'], p['lon']) for p in e['geometry']]))
        elif e['type'] == 'node' and t.get('natural') == 'peak' and t.get('ele'):
            x, y = to_px(e['lat'], e['lon'])
            if 0 <= x <= PX and 0 <= y <= PY:
                moc.append(dict(ten=ten or 'núi', loai='nui', cao=float(t['ele']), x=x, y=y, nguon='OpenStreetMap'))
        elif e['type'] == 'way' and t.get('historic') == 'archaeological_site':
            g = e['geometry']
            x, y = to_px(sum(p['lat'] for p in g) / len(g), sum(p['lon'] for p in g) / len(g))
            moc.append(dict(ten=ten, loai='bai_coc', x=x, y=y, nguon='OpenStreetMap; cửa sông Chanh – BTLSQG'))
        elif e['type'] == 'node' and t.get('historic') == 'battlefield':
            x, y = to_px(e['lat'], e['lon'])
            moc.append(dict(ten=ten + ' (Tràng Kênh)', loai='di_tich', x=x, y=y, nguon='OpenStreetMap'))
    for m in MOC_THEM:
        x, y = to_px(m['lat'], m['lon'])
        moc.append(dict(ten=m['ten'], loai=m['loai'], x=x, y=y, nguon=m['nguon']))
    return vung, duong, moc


JS_VE = r"""
(args) => {
  const {W, H, vung, duong, moc, soDo, mui} = args;
  const c = document.createElement('canvas'); c.width = W; c.height = H;
  const g = c.getContext('2d');
  const nen = soDo ? '#efe7d2' : '#000', nuoc = soDo ? '#8fc3ea' : '#fff';
  g.fillStyle = nen; g.fillRect(0, 0, W, H);
  // vùng nước: vòng ngoài tô nước, vòng trong (cồn, đảo giữa sông) tô lại màu đất
  for (const vai of ['outer', 'inner']) {
    g.fillStyle = vai === 'outer' ? nuoc : nen;
    for (const v of vung.filter(v => v.vai === vai)) {
      g.beginPath(); v.diem.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.closePath(); g.fill();
    }
  }
  g.strokeStyle = nuoc; g.lineCap = 'round'; g.lineJoin = 'round';
  for (const d of duong) {
    g.lineWidth = d.rong; g.beginPath(); d.diem.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke();
  }
  if (soDo) {
    const chu = (s, x, y, mau, co = 15, dam = false) => {
      g.font = `${dam ? 'bold ' : ''}${co}px Arial`; g.lineWidth = 4; g.strokeStyle = '#fff'; g.strokeText(s, x, y);
      g.fillStyle = mau; g.fillText(s, x, y);
    };
    for (const m of moc) {
      if (m.loai === 'nui') {
        g.fillStyle = '#7a8a5a'; g.beginPath(); g.moveTo(m.x, m.y - 9); g.lineTo(m.x - 7, m.y + 5); g.lineTo(m.x + 7, m.y + 5); g.fill();
        if (m.cao >= 80) chu(`${m.ten} ${m.cao} m`, m.x + 8, m.y + 4, '#4a5a2a', 12);
      } else if (m.loai === 'bai_coc') {
        g.fillStyle = '#fff'; g.strokeStyle = '#000'; g.lineWidth = 2; g.fillRect(m.x - 9, m.y - 9, 18, 18); g.strokeRect(m.x - 9, m.y - 9, 18, 18);
        g.beginPath(); g.moveTo(m.x - 6, m.y - 6); g.lineTo(m.x + 6, m.y + 6); g.moveTo(m.x + 6, m.y - 6); g.lineTo(m.x - 6, m.y + 6); g.stroke();
        chu(m.ten, m.x + 13, m.y + 5, '#900', 14, true);
      } else {
        g.fillStyle = '#c00'; g.beginPath(); g.arc(m.x, m.y, 5, 0, 7); g.fill(); chu(m.ten, m.x - 250, m.y - 8, '#900', 13);
      }
    }
    // mũi tên: [điểm đầu, điểm giữa, điểm cuối], kiểu 'viet' (đỏ liền) / 'nguyen' (đen nét đứt)
    for (const a of mui) {
      const [p0, p1, p2] = a.diem;
      g.lineWidth = 7; g.strokeStyle = a.kieu === 'viet' ? '#d9261c' : '#111';
      g.setLineDash(a.kieu === 'viet' ? [] : [18, 10]);
      g.beginPath(); g.moveTo(...p0); g.quadraticCurveTo(...p1, ...p2); g.stroke(); g.setLineDash([]);
      const ang = Math.atan2(p2[1] - p1[1], p2[0] - p1[0]);
      g.fillStyle = g.strokeStyle; g.beginPath(); g.moveTo(p2[0] + 16 * Math.cos(ang), p2[1] + 16 * Math.sin(ang));
      g.lineTo(p2[0] + 14 * Math.cos(ang + 2.4), p2[1] + 14 * Math.sin(ang + 2.4));
      g.lineTo(p2[0] + 14 * Math.cos(ang - 2.4), p2[1] + 14 * Math.sin(ang - 2.4)); g.fill();
      if (a.nhan) chu(a.nhan, a.nhan_xy[0], a.nhan_xy[1], a.kieu === 'viet' ? '#a00' : '#000', 14, true);
    }
    g.fillStyle = 'rgba(255,255,255,0.88)'; g.fillRect(0, 0, W, 72);
    for (const t of args.chu) chu(t.s, t.x, t.y, t.mau, t.co, t.dam);
    // thước tỉ lệ 1 km
    const km = args.km;
    g.fillStyle = '#000'; g.fillRect(20, H - 40, km, 6); chu('1 km', 20 + km + 8, H - 32, '#000', 14);
    chu('Nền sông: © OpenStreetMap (ODbL), bản đồ hiện đại. Bố cục quân: theo Wikipedia, BTLSQG, BQL Vịnh Hạ Long, Znews; bản đồ Lưu Ly (CC BY 3.0).', 20, H - 12, '#333', 13);
  }
  return c.toDataURL('image/png');
}
"""


def ve(vung, duong, moc, so_do=False, mui=None, chu=None):
    import base64
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        url = pg.evaluate(JS_VE, dict(W=PX, H=PY, vung=vung, duong=duong, moc=moc, soDo=so_do,
                                       mui=mui or [], chu=chu or [], km=1000 / RONG_M * PX))
        b.close()
    return base64.b64decode(url.split(',', 1)[1])


def P(lat, lon):
    return list(to_px(lat, lon))


# Bố cục lực lượng theo nguồn (vị trí mũi tên là ước lượng để minh họa hướng đánh)
MUI = [
    dict(kieu='nguyen', diem=[P(20.984, 106.772), P(20.955, 106.775), P(20.93, 106.778)],
         nhan='Thủy quân Nguyên (Ô Mã Nhi, Phàn Tiếp) rút ra biển', nhan_xy=P(20.933, 106.700)),
    dict(kieu='viet', diem=[P(20.984, 106.792), P(20.966, 106.792), P(20.948, 106.781)],
         nhan='Trần Hưng Đạo – Điền Công (phía trên sông)', nhan_xy=P(20.962, 106.797)),
    dict(kieu='viet', diem=[P(20.950, 106.715), P(20.944, 106.745), P(20.944, 106.768)],
         nhan='Đoàn thuyền hai vua Trần (từ Hiệp Sơn, đánh phía sau)', nhan_xy=P(20.926, 106.700)),
    dict(kieu='viet', diem=[P(20.958, 106.752), P(20.952, 106.762), P(20.951, 106.772)],
         nhan='Bộ binh Tràng Kênh (chặn hậu quân Phàn Tiếp)', nhan_xy=P(20.968, 106.735)),
    dict(kieu='viet', diem=[P(20.845, 106.786), P(20.875, 106.776), P(20.905, 106.776)],
         nhan='Nguyễn Khoái – phía dưới sông, nhử địch, chặn đường ra biển', nhan_xy=P(20.858, 106.790)),
    dict(kieu='viet', diem=[P(20.905, 106.815), P(20.915, 106.800), P(20.920, 106.784)],
         nhan='Phục binh đảo Hà Nam', nhan_xy=P(20.900, 106.805)),
]
CHU = [
    dict(s='TRẬN BẠCH ĐẰNG 1288 – SƠ ĐỒ BỐ CỤC SA BÀN (BẢN NHÁP CHỜ GV SỬ DUYỆT)', x=20, y=34, mau='#13306b', co=20, dam=True),
    dict(s='Ngày 8/3 năm Mậu Tý (9/4/1288). Cọc cắm ngược dòng, nghiêng 30–45°, đầu phủ cỏ; đánh khi triều rút.', x=20, y=60, mau='#333', co=14, dam=False),
    dict(s='Sông Đá Bạc', x=P(20.9715, 106.7805)[0], y=P(20.9715, 106.7805)[1], mau='#1b4f8a', co=15, dam=True),
    dict(s='Sông Giá', x=P(20.951, 106.722)[0], y=P(20.951, 106.722)[1], mau='#1b4f8a', co=15, dam=True),
    dict(s='Sông Bạch Đằng', x=P(20.895, 106.758)[0], y=P(20.895, 106.758)[1], mau='#1b4f8a', co=16, dam=True),
    dict(s='Sông Chanh', x=P(20.915, 106.835)[0], y=P(20.915, 106.835)[1], mau='#1b4f8a', co=15, dam=True),
    dict(s='Sông Rút', x=P(20.880, 106.800)[0], y=P(20.880, 106.800)[1], mau='#1b4f8a', co=15, dam=True),
    dict(s='ĐẢO HÀ NAM', x=P(20.893, 106.815)[0], y=P(20.893, 106.815)[1], mau='#5a4a2a', co=17, dam=True),
    dict(s='Núi Tràng Kênh (đá vôi)', x=P(20.962, 106.722)[0], y=P(20.962, 106.722)[1], mau='#4a5a2a', co=15, dam=True),
    dict(s='Yên Giang', x=P(20.942, 106.792)[0], y=P(20.942, 106.792)[1], mau='#5a4a2a', co=15, dam=True),
    dict(s='↓ ra cửa Nam Triệu, biển', x=P(20.840, 106.770)[0], y=P(20.840, 106.770)[1], mau='#1b4f8a', co=15, dam=True),
]

if __name__ == '__main__':
    osm, thu_muc = sys.argv[1], sys.argv[2]
    so_do = sys.argv[3] if len(sys.argv) > 3 else ''
    vung, duong, moc = doc_osm(osm)
    open(f'{thu_muc}/bach-dang-nuoc.png', 'wb').write(ve(vung, duong, moc))
    json.dump(dict(khung=dict(nam=NAM, bac=BAC, tay=TAY, dong=DONG, rong_m=RONG_M, cao_m=CAO_M, px=PX, py=PY),
                   moc=moc, ghi_chu='Dữ liệu bản đồ © OpenStreetMap (ODbL). Tọa độ x, y tính theo điểm ảnh của bach-dang-nuoc.png.'),
              open(f'{thu_muc}/bach-dang-moc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'mặt nạ {PX}x{PY}, khung {RONG_M/1000:.1f} x {CAO_M/1000:.1f} km, {len(moc)} điểm mốc')
    if so_do:
        open(so_do, 'wb').write(ve(vung, duong, moc, so_do=True, mui=MUI, chu=CHU))
        print('đã vẽ sơ đồ', so_do)
