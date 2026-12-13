# sa_ban_bach_dang.py – Sa bàn trận Bạch Đằng 1288 (bản 2: địa hình thật + bố cục theo sử liệu)
#
# Chạy (không cần mở giao diện Blender):
#   blender -b -P tools/blender/sa_ban_bach_dang.py -- video <ra.mp4> [file.blend]   # video 36 giây cho hologram
#   blender -b -P tools/blender/sa_ban_bach_dang.py -- anh   <thu_muc> [khung,khung] # chụp vài khung hình để duyệt
#   blender -b -P tools/blender/sa_ban_bach_dang.py -- nhe   <ra.glb>                # mô hình nhẹ xoay được cho Web App
#
# Căn cứ (xem docs/tai-nguyen/sa-ban-bach-dang-su-lieu.md – CHỜ GV LỊCH SỬ DUYỆT):
#   - Dòng sông, núi: dữ liệu OpenStreetMap (ODbL) trích bằng tools/blender/lay_dia_hinh_bach_dang.py.
#   - 3 bãi cọc khảo cổ: Yên Giang (cửa sông Chanh), đồng Vạn Muối (cửa sông Rút), đồng Má Ngựa (cửa sông Kênh,
#     vị trí ước lượng). Hai bãi sau nay là ruộng: sa bàn mở lại bãi bồi cửa sông xưa nối ra sông.
#   - Cọc cắm ngược dòng, nghiêng 30–45° (một số đứng thẳng), đầu phủ cỏ; không vẽ nón sắt (nguồn chưa thống nhất).
#   - Các cánh quân: Trần Hưng Đạo (Điền Công, phía trên sông), hai vua Trần (từ Hiệp Sơn qua sông Giá, đánh phía sau),
#     bộ binh Tràng Kênh, Nguyễn Khoái (phía dưới sông, nhử địch rồi chặn đường ra biển), phục binh đảo Hà Nam,
#     bè lửa (thuyền chở cỏ khô, củi) thả trôi theo triều rút.
# Tỉ lệ ngang 1 đơn vị ≈ 0,8 km; chiều cao núi, cọc, thuyền được PHÓNG ĐẠI để nhìn rõ (sa bàn, không phải tỉ lệ thật).
# Mô hình tự dựng bằng code, không dùng mô hình của người khác.

import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['anh', '.']
CHE_DO = argv[0]                         # video | anh | nhe
RA = argv[1] if len(argv) > 1 else '.'
THEM = argv[2] if len(argv) > 2 else ''
NHE = CHE_DO == 'nhe'
DU_LIEU = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'du-lieu')

FPS = 24
KET = 36 * FPS                            # 36 giây
# Các pha (khung hình): nhử địch → tới bãi cọc → triều rút → đánh → bè lửa → bắt thuyền
F_TOI, F_RUT0, F_RUT1, F_DANH, F_LUA, F_BAT = 300, 330, 450, 450, 520, 700

NUOC_LEN, NUOC_RUT = 0.02, -0.12          # mực nước khi triều lên / triều rút
DAY_COC = -0.10                           # đáy bãi cọc (lộ ra khi triều rút; đủ sâu để cọc cao mà triều lên vẫn ngập đầu cọc)
rng = np.random.default_rng(1288)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 0, KET

# =====================================================================
# 1. ĐỌC MẶT NẠ SÔNG (OSM) VÀ CẮT KHUNG SA BÀN
# =====================================================================
anh = bpy.data.images.load(os.path.join(DU_LIEU, 'bach-dang-nuoc.png'))
W0, H0 = anh.size
buf = np.empty(W0 * H0 * 4, np.float32)
anh.pixels.foreach_get(buf)
MAT_NA = buf.reshape(H0, W0, 4)[::-1, :, 0] > 0.5          # hàng 0 = phía Bắc (giống ảnh)
MOC = json.load(open(os.path.join(DU_LIEU, 'bach-dang-moc.json'), encoding='utf-8'))['moc']

# khung cắt (điểm ảnh của mặt nạ): video lấy cả vùng; bản nhẹ chỉ lấy trận địa chính (Tràng Kênh → các bãi cọc)
CX0, CX1, CY0, CY1 = (250, 710, 110, 560) if NHE else (160, 870, 0, 820)
S = 0.02                                                 # 1 điểm ảnh = 0,02 đơn vị
MX, MY = (CX0 + CX1) / 2, (CY0 + CY1) / 2
NW, NH = CX1 - CX0, CY1 - CY0
HX, HY = NW * S / 2, NH * S / 2                          # nửa bề ngang / dọc sa bàn


def w(px, py):
    """Điểm ảnh mặt nạ → tọa độ thế giới (x Đông, y Bắc)."""
    return ((px - MX) * S, (MY - py) * S)


def p(x, y):
    """Tọa độ thế giới → điểm ảnh trong khung cắt."""
    return (int(round(x / S + MX)) - CX0, int(round(MY - y / S)) - CY0)


nuoc = MAT_NA[CY0:CY1, CX0:CX1].copy()
_NY, _NX = np.nonzero(nuoc)


def gan_nuoc_nhat(px, py):
    """Điểm nước gần nhất, theo điểm ảnh mặt nạ gốc."""
    i = np.argmin((_NX - (px - CX0)) ** 2 + (_NY - (py - CY0)) ** 2)
    return _NX[i] + CX0, _NY[i] + CY0


# Bãi bồi cửa sông xưa: nối các bãi cọc nằm trong đồng ruộng hiện nay ra dòng nước gần nhất
bai = np.zeros_like(nuoc)
BAI_COC = [m for m in MOC if m['loai'] == 'bai_coc']
yy, xx = np.mgrid[0:NH, 0:NW]
for m in BAI_COC:
    tx, ty = gan_nuoc_nhat(m['x'], m['y'])
    for t in np.linspace(0, 1, 60):
        cx = m['x'] + (tx - m['x']) * t - CX0
        cy = m['y'] + (ty - m['y']) * t - CY0
        bai |= (xx - cx) ** 2 + (yy - cy) ** 2 < 7 ** 2
    bai |= (xx - (m['x'] - CX0)) ** 2 + (yy - (m['y'] - CY0)) ** 2 < 11 ** 2
nuoc_bai = nuoc | bai


def khoang_cach(mask, toi_da=60):
    """Khoảng cách (điểm ảnh) tới ô True gần nhất."""
    d = np.where(mask, 0, toi_da).astype(np.float32)
    for _ in range(toi_da):
        n = d.copy()
        n[1:, :] = np.minimum(n[1:, :], d[:-1, :] + 1); n[:-1, :] = np.minimum(n[:-1, :], d[1:, :] + 1)
        n[:, 1:] = np.minimum(n[:, 1:], d[:, :-1] + 1); n[:, :-1] = np.minimum(n[:, :-1], d[:, 1:] + 1)
        if np.array_equal(n, d):
            break
        d = n
    return d


dD = khoang_cach(nuoc_bai)          # trên đất: cách nước bao xa
dN = khoang_cach(~nuoc_bai)         # dưới nước: cách bờ bao xa


def nhieu(tan_so, seed):
    """Nhiễu mượt (cộng vài sóng sin lệch pha)."""
    r = np.random.default_rng(seed)
    z = np.zeros((NH, NW), np.float32)
    for k in range(6):
        a = r.uniform(0, 2 * math.pi); f_ = tan_so * (1.6 ** k); ph = r.uniform(0, 6.3)
        z += np.sin((xx * math.cos(a) + yy * math.sin(a)) * f_ + ph) / (1.5 ** k)
    return z / 2.5


N1 = nhieu(0.03, 1)
# Độ cao (đơn vị). Lòng sông nông ở mép (lộ bãi bùn khi triều rút), sâu ở giữa dòng
h_nuoc = -0.012 - 0.05 * np.clip(dN / 4, 0, 1) - 0.12 * np.clip((dN - 4) / 22, 0, 1) ** 0.7
h_dat = 0.035 * np.clip(dD / 4, 0.35, 1) + 0.05 * np.clip(dD / 40, 0, 1) + 0.025 * N1 * np.clip(dD / 8, 0, 1)
CAO = np.where(nuoc, h_nuoc, h_dat)
dB = khoang_cach(~bai, 12)          # trong bãi bồi: cách mép bãi bao xa
CAO = np.where(bai & ~nuoc, -0.03 - 0.07 * np.clip(dB / 6, 0, 1), CAO)
# Núi đá vôi (Tràng Kênh…): khối dốc đứng tại vị trí, độ cao thật trên OSM, phóng đại chiều cao
for m in MOC:
    if m['loai'] != 'nui':
        continue
    cx, cy = m['x'] - CX0, m['y'] - CY0
    if not (0 <= cx < NW and 0 <= cy < NH):
        continue
    hm = m['cao'] * 0.009               # phóng đại chiều cao gấp nhiều lần để thấy rõ dãy núi đá
    rw = 5 + m['cao'] * 0.045
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / rw
    khoi = 0.35 * hm * np.exp(-r ** 2) * (1 + 0.18 * nhieu(0.35, int(m['cao'])))   # chân núi; tháp đá dựng ở mục 4
    CAO = np.maximum(CAO, np.where(dD > 1, khoi + 0.035, CAO))
DOC = np.hypot(*np.gradient(CAO)) / S                    # độ dốc (chỗ dốc tô đá xám)
print(f'[sa_ban] độ cao lớn nhất {CAO.max():.2f}, tại Hoàng Tôn {CAO[187 - CY0, 295 - CX0]:.2f}')


def cao_tai(x, y):
    px, py = p(x, y)
    return float(CAO[min(max(py, 0), NH - 1), min(max(px, 0), NW - 1)])


TRON = NHE                                               # bản nhẹ: sa bàn bo tròn kiểu bàn trưng bày bảo tàng


def ban_kinh_bien(goc):
    """Bán kính mép sa bàn tròn (siêu elip bậc 6: bo góc nhưng vẫn giữ núi đá Tràng Kênh ở góc)."""
    c, s_ = abs(math.cos(goc)), abs(math.sin(goc))
    return (c ** 6 / HX ** 6 + s_ ** 6 / HY ** 6) ** (-1 / 6)


def ngoai_khung(x, y):
    if TRON:
        return math.hypot(x, y) >= ban_kinh_bien(math.atan2(y, x)) * 0.97
    return not (-HX < x < HX and -HY < y < HY)


def la_nuoc(x, y):
    px, py = p(x, y)
    return bool(0 <= px < NW and 0 <= py < NH and nuoc_bai[py, px])


def ve_nuoc(pos):
    """Kéo một điểm (thế giới) vào lòng sông gần nhất."""
    if la_nuoc(*pos):
        return np.array(pos, float)
    px, py = p(*pos)
    return np.array(w(*gan_nuoc_nhat(px + CX0, py + CY0)), float)


# =====================================================================
# 2. VẬT LIỆU
# =====================================================================
def vat_lieu(ten, mau=(1, 1, 1), anh=None, nham=0.8, phat=0.0, alpha=1.0, kim=0.0):
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = nham
    b.inputs['Metallic'].default_value = kim
    if anh is not None:
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = anh
        m.node_tree.links.new(t.outputs['Color'], b.inputs['Base Color'])
    else:
        b.inputs['Base Color'].default_value = (*mau, 1)
    if phat:
        b.inputs['Emission Color'].default_value = (*mau, 1)
        b.inputs['Emission Strength'].default_value = phat
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        m.surface_render_method = 'BLENDED'
    return m


# ---- VẬT LIỆU GIỐNG THẬT: ảnh chụp thật CC0 (Poly Haven, assets/models/nguon/_vat-lieu/) + vân thủ tục ----
# Bản nhẹ (glTF) sẽ "nướng" toàn bộ về vài ảnh (xem mục 9); bản video render thẳng các vật liệu này.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vat_lieu_that as vlt                                           # noqa: E402


def lam_mo(a, lan=3):
    """Làm mịn mặt nạ (trung bình 3×3 lặp lại) để ranh giới cỏ / bùn / rừng không bị răng cưa."""
    a = a.astype(np.float32)
    for _ in range(lan):
        a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
    return a


def anh_mat_na(ten, r, g, b):
    """Ghép 3 mặt nạ (0..1) thành 1 ảnh dữ liệu khớp UV địa hình (hàng 0 của mảng = phía Bắc)."""
    a = np.stack([r, g, b, np.ones_like(r)], -1)[::-1]
    img = bpy.data.images.new(ten, a.shape[1], a.shape[0], alpha=False, float_buffer=True)
    img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel())
    img.pack()
    return img


K_BUN = lam_mo(nuoc_bai)                                             # lòng sông + bãi bồi: bùn
K_SAU = lam_mo(np.clip(dN / 18, 0, 1) * nuoc)                        # giữa dòng sâu: bùn sẫm hơn
K_LO = lam_mo(bai & ~nuoc)                                           # bãi bồi lộ khi triều rút: bùn ướt sáng
K_SU = lam_mo((~nuoc_bai) & (dD < 9)) * (1 - K_BUN)                  # dải rừng sú vẹt sát bờ
K_RUNG = lam_mo(np.clip((N1 + 0.02) / 0.12, 0, 1) * (dD > 4))        # mảng rừng trên đất liền
K_DA = lam_mo(np.clip((DOC - 0.9) / 0.8, 0, 1) * (CAO > 0.12))       # vách đá vôi dốc
MN_A = anh_mat_na('matna_a', K_BUN, K_SU, K_RUNG)
MN_B = anh_mat_na('matna_b', K_DA, K_SAU, K_LO)


class Nut:
    """Viết gọn cây nút vật liệu Blender."""
    def __init__(self, m):
        self.m = m; self.n = m.node_tree.nodes; self.l = m.node_tree.links
        self.b = self.n['Principled BSDF']

    def moi(self, loai, **gt):
        x = self.n.new(loai)
        for k, v in gt.items():
            setattr(x, k, v)
        return x

    def noi(self, a, b):
        self.l.new(a, b)

    def so(self, phep, a, b=None, c=None, kep=False):
        x = self.moi('ShaderNodeMath', operation=phep, use_clamp=kep)
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                x.inputs[i].default_value = v
            else:
                self.noi(v, x.inputs[i])
        return x.outputs[0]

    def tron_mau(self, f, a, b, kieu='MIX'):
        x = self.moi('ShaderNodeMix', data_type='RGBA', blend_type=kieu)
        for o, v in ((x.inputs[0], f), (x.inputs[6], a), (x.inputs[7], b)):
            if isinstance(v, (int, float)):
                o.default_value = v
            elif isinstance(v, tuple):
                o.default_value = (*v, 1) if len(v) == 3 else v
            else:
                self.noi(v, o)
        return x.outputs[2]

    def tron_so(self, f, a, b):
        x = self.moi('ShaderNodeMix', data_type='FLOAT')
        for o, v in ((x.inputs[0], f), (x.inputs[2], a), (x.inputs[3], b)):
            if isinstance(v, (int, float)):
                o.default_value = v
            else:
                self.noi(v, o)
        return x.outputs[0]

    def doan(self, v, a, b):
        """Ánh xạ tuyến tính [a, b] → [0, 1] (có kẹp) – tạo ranh giới mềm."""
        x = self.moi('ShaderNodeMapRange', clamp=True)
        self.noi(v, x.inputs['Value']); x.inputs['From Min'].default_value = a; x.inputs['From Max'].default_value = b
        return x.outputs['Result']

    def toa_do(self, co):
        tc = self.moi('ShaderNodeTexCoord')
        ma = self.moi('ShaderNodeMapping'); ma.inputs['Scale'].default_value = (1 / co,) * 3
        self.noi(tc.outputs['Object'], ma.inputs['Vector'])
        return ma.outputs['Vector']

    def anh(self, bo, tep, co, hop=False, du_lieu=False):
        t = self.moi('ShaderNodeTexImage')
        t.image = vlt._anh(os.path.join(vlt.THU_MUC_VAT_LIEU, bo, tep), du_lieu)
        if hop:
            t.projection = 'BOX'; t.projection_blend = 0.3
        self.noi(self.toa_do(co), t.inputs['Vector'])
        return t.outputs['Color']

    def hsv(self, mau, bao_hoa=1.0, sang=1.0):
        x = self.moi('ShaderNodeHueSaturation')
        x.inputs['Saturation'].default_value = bao_hoa; x.inputs['Value'].default_value = sang
        self.noi(mau, x.inputs['Color'])
        return x.outputs['Color']

    def do_sang(self, mau):
        x = self.moi('ShaderNodeRGBToBW'); self.noi(mau, x.inputs['Color']); return x.outputs['Val']

    def nhieu(self, co, chi_tiet=6.0):
        x = self.moi('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = 1.0
        x.inputs['Detail'].default_value = chi_tiet
        self.noi(self.toa_do(co), x.inputs['Vector'])
        return x.outputs['Fac']

    def tan_la(self, co, toi, sang_, chieu='2D'):
        """Tán cây nhìn từ trên: mỗi ô Voronoi là một tán, giữa tán sáng, khe giữa các tán tối (như ảnh chụp từ trên cao).
        Trả về (màu, độ cao vòm tán)."""
        v = self.moi('ShaderNodeTexVoronoi', voronoi_dimensions=chieu)
        v.inputs['Scale'].default_value = 1.0; v.inputs['Randomness'].default_value = 0.9
        self.noi(self.toa_do(co), v.inputs['Vector'])
        vom = self.so('POWER', self.doan(v.outputs['Distance'], 0.62, 0.0), 0.6)
        r = self.moi('ShaderNodeSeparateColor'); self.noi(v.outputs['Color'], r.inputs['Color'])
        dai = self.moi('ShaderNodeValToRGB'); self.noi(r.outputs[0], dai.inputs['Fac'])
        dai.color_ramp.elements[0].color = (*toi, 1); dai.color_ramp.elements[1].color = (*sang_, 1)
        bong = self.so('MULTIPLY_ADD', vom, 0.6, 0.4)
        return self.tron_mau(1.0, dai.outputs['Color'], bong, 'MULTIPLY'), vom

    def gan(self, mau, nham, cao=None, xa=0.006, luc=0.8):
        self.noi(mau, self.b.inputs['Base Color']) if not isinstance(mau, tuple) else None
        if isinstance(nham, (int, float)):
            self.b.inputs['Roughness'].default_value = nham
        else:
            self.noi(nham, self.b.inputs['Roughness'])
        if cao is not None:
            bu = self.moi('ShaderNodeBump'); bu.inputs['Distance'].default_value = xa; bu.inputs['Strength'].default_value = luc
            self.noi(cao, bu.inputs['Height']); self.noi(bu.outputs['Normal'], self.b.inputs['Normal'])


def vl_moi(ten):
    m = bpy.data.materials.new(ten); m.use_nodes = True
    return m, Nut(m)


# Mặt đất: cỏ (ảnh thật) → rừng (tán cây) → sú vẹt → vách đá vôi → bùn lòng sông, trộn theo mặt nạ + nhiễu
def vl_dia_hinh():
    m, N = vl_moi('DiaHinh')
    uv = N.moi('ShaderNodeUVMap', uv_map='UVMap')
    def mat_na(img):
        t = N.moi('ShaderNodeTexImage', image=img, interpolation='Cubic', extension='EXTEND')
        N.noi(uv.outputs['UV'], t.inputs['Vector'])
        s_ = N.moi('ShaderNodeSeparateColor'); N.noi(t.outputs['Color'], s_.inputs['Color'])
        return s_.outputs
    a, b_ = mat_na(MN_A), mat_na(MN_B)
    vo = N.so('SUBTRACT', N.nhieu(0.35), 0.5)                        # nhiễu làm vỡ ranh giới
    vo_nho = N.so('SUBTRACT', N.nhieu(0.06), 0.5)
    def ranh(k, rong=0.3, lech=0.5):
        return N.doan(N.so('ADD', N.so('ADD', k, N.so('MULTIPLY', vo, 0.55)), N.so('MULTIPLY', vo_nho, 0.25)), lech - rong / 2, lech + rong / 2)
    # cỏ, ruộng hoang: ảnh cỏ thật ở 2 cỡ, nhuộm theo mảng lớn (chỗ úa vàng, chỗ xanh)
    co1 = N.anh('grass_ground', 'mau.jpg', 0.22); co2 = N.anh('grass_ground', 'mau.jpg', 0.07)
    co = N.tron_mau(0.45, co1, co2, 'OVERLAY')
    co = N.tron_mau(N.doan(N.nhieu(0.9, 3), 0.35, 0.65), N.tron_mau(1.0, co, (0.80, 0.98, 0.42), 'MULTIPLY'),
                    N.tron_mau(1.0, co, (0.55, 0.92, 0.38), 'MULTIPLY'))
    co = N.hsv(N.tron_mau(0.35, co, (0.16, 0.30, 0.07)), 1.1, 0.95)                   # đồng cỏ ẩm vùng cửa sông: xanh hơn
    cao = N.so('MULTIPLY', N.do_sang(co2), 0.25)
    nham = 0.92
    # rừng trên đất liền (tán to) và sú vẹt (tán nhỏ, sẫm, sát mép nước)
    rung, vom_r = N.tan_la(0.030, (0.035, 0.075, 0.025), (0.13, 0.20, 0.06))
    su, vom_s = N.tan_la(0.015, (0.040, 0.065, 0.030), (0.12, 0.16, 0.07))
    k_r = ranh(a[2], 0.35, 0.45); k_s = ranh(a[1], 0.4, 0.4)
    mau = N.tron_mau(k_r, co, rung)
    cao = N.tron_so(k_r, cao, N.so('MULTIPLY', vom_r, 1.0))
    mau = N.tron_mau(k_s, mau, su)
    cao = N.tron_so(k_s, cao, N.so('MULTIPLY', vom_s, 0.6))
    nham = N.tron_so(k_s, N.tron_so(k_r, nham, 0.85), 0.85)
    # vách đá vôi xám (ảnh đá hộc thật, nhạt màu)
    da = N.hsv(N.anh('castle_wall_varriation', 'mau.jpg', 0.12, hop=True), 0.35, 1.15)
    k_d = ranh(b_[0], 0.3, 0.4)
    mau = N.tron_mau(k_d, mau, da)
    cao = N.tron_so(k_d, cao, N.so('MULTIPLY', N.do_sang(da), 0.7))
    nham = N.tron_so(k_d, nham, 0.8)
    # bùn: ảnh vữa đất thật nhuộm nâu xám; bãi lộ khi triều rút sáng và ướt, giữa dòng sẫm
    bun_g = N.anh('clay_plaster', 'mau.jpg', 0.10)
    bun = N.tron_mau(1.0, N.hsv(bun_g, 0.45, 0.62), (0.62, 0.56, 0.46), 'MULTIPLY')
    bun = N.tron_mau(N.doan(b_[1], 0.0, 1.0), bun, N.tron_mau(1.0, bun, (0.42, 0.40, 0.36), 'MULTIPLY'))
    bun = N.tron_mau(N.so('MULTIPLY', b_[2], 0.6), bun, N.tron_mau(1.0, bun, (1.25, 1.18, 1.05), 'MULTIPLY'))
    k_b = ranh(a[0], 0.18, 0.5)
    mau = N.tron_mau(k_b, mau, bun)
    cao = N.tron_so(k_b, cao, N.so('MULTIPLY', N.do_sang(bun_g), 0.15))
    nham = N.tron_so(k_b, nham, N.tron_so(b_[2], 0.55, 0.32))
    N.gan(mau, nham, cao, xa=0.004, luc=0.7)
    return m


def vl_anh(ten, bo, co, bao_hoa=1.0, sang=1.0, nhuom=(1, 1, 1), nham=0.85, loi=0.5):
    """Vật liệu ảnh thật dán theo tọa độ vật thể (chiếu hộp), lồi lõm theo độ sáng ảnh."""
    m, N = vl_moi(ten)
    mau = N.tron_mau(1.0, N.hsv(N.anh(bo, 'mau.jpg', co, hop=True), bao_hoa, sang), nhuom, 'MULTIPLY')
    N.gan(mau, nham, N.do_sang(mau), xa=co * 0.03, luc=loi)
    return m


def vl_nui_da():
    """Núi đá vôi: mặt dốc là đá xám (ảnh thật), gờ và đỉnh bằng có cây bụi bám (theo hướng pháp tuyến)."""
    m, N = vl_moi('NuiDaVoi')
    da = N.hsv(N.anh('castle_wall_varriation', 'mau.jpg', 0.10, hop=True), 0.25, 0.82)
    vet = N.tron_mau(N.doan(N.nhieu(0.05, 4), 0.55, 0.8), da, N.tron_mau(1.0, da, (0.55, 0.55, 0.50), 'MULTIPLY'))  # vệt nước chảy sẫm
    cay, vom = N.tan_la(0.010, (0.04, 0.08, 0.03), (0.13, 0.21, 0.07), '3D')
    hh = N.moi('ShaderNodeNewGeometry'); z = N.moi('ShaderNodeSeparateXYZ'); N.noi(hh.outputs['Normal'], z.inputs['Vector'])
    k = N.doan(N.so('ADD', z.outputs['Z'], N.so('MULTIPLY', N.so('SUBTRACT', N.nhieu(0.03), 0.5), 0.9)), 0.12, 0.42)
    mau = N.tron_mau(k, vet, cay)
    cao = N.tron_so(k, N.so('MULTIPLY', N.do_sang(da), 0.8), vom)
    N.gan(mau, N.tron_so(k, 0.78, 0.85), cao, xa=0.004, luc=0.9)
    return m


def vl_tan_cay():
    m, N = vl_moi('TanCay')
    mau, vom = N.tan_la(0.011, (0.035, 0.08, 0.025), (0.15, 0.23, 0.07), '3D')
    mau = N.tron_mau(N.doan(N.nhieu(0.4, 2), 0.3, 0.7), mau, N.tron_mau(1.0, mau, (1.15, 1.1, 0.8), 'MULTIPLY'))
    N.gan(mau, 0.85, vom, xa=0.003, luc=1.0)
    return m


def vl_lop_dat():
    """Vách cắt sa bàn: các dải đất (ảnh UV) nhân vân đất thật."""
    m, N = vl_moi('VachDat')
    _lop = np.array([(0.42, 0.40, 0.36)] * 14 + [(0.58, 0.46, 0.28)] * 16 + [(0.44, 0.30, 0.18)] * 20 + [(0.24, 0.17, 0.10)] * 12
                    + [(0.18, 0.22, 0.10)] * 2, np.float32)
    _lop *= (0.92 + 0.16 * rng.random((64, 1))).astype(np.float32)
    img = bpy.data.images.new('lop_dat', 4, 64, alpha=False)
    img.pixels.foreach_set(np.concatenate([np.repeat(_lop[:, None, :], 4, 1), np.ones((64, 4, 1), np.float32)], -1).astype(np.float32).ravel())
    img.pack()
    uv = N.moi('ShaderNodeUVMap', uv_map='UVMap')
    t = N.moi('ShaderNodeTexImage', image=img); N.noi(uv.outputs['UV'], t.inputs['Vector'])
    van = N.hsv(N.anh('clay_plaster', 'mau.jpg', 0.18, hop=True), 0.2, 1.6)
    mau = N.tron_mau(1.0, t.outputs['Color'], van, 'MULTIPLY')
    N.gan(mau, 0.9, N.do_sang(van), xa=0.004, luc=0.6)
    return m


def vl_buom_coi():
    """Buồm cót tre đan (thuyền Nguyên): sợi đan 2 chiều + vết bẩn."""
    m, N = vl_moi('BuomCot')
    s1 = N.moi('ShaderNodeTexWave', wave_type='BANDS', bands_direction='Y'); s1.inputs['Scale'].default_value = 1.0
    N.noi(N.toa_do(0.004), s1.inputs['Vector'])
    s2 = N.moi('ShaderNodeTexWave', wave_type='BANDS', bands_direction='Z'); s2.inputs['Scale'].default_value = 1.0
    N.noi(N.toa_do(0.004), s2.inputs['Vector'])
    dan = N.so('MULTIPLY', s1.outputs['Fac'], s2.outputs['Fac'])
    mau = N.tron_mau(N.doan(dan, 0.0, 0.8), (0.60, 0.50, 0.32), (0.86, 0.76, 0.55))
    mau = N.tron_mau(N.doan(N.nhieu(0.05, 3), 0.45, 0.8), mau, N.tron_mau(1.0, mau, (0.6, 0.55, 0.48), 'MULTIPLY'))
    N.gan(mau, 0.9, dan, xa=0.001, luc=0.5)
    return m


def vl_nuoc():
    """Nước cửa sông Bạch Đằng: phù sa đục nâu xanh, mặt bóng phản chiếu trời, gợn sóng nhỏ (ảnh pháp tuyến lặp)."""
    m = vat_lieu('Nuoc', (0.085, 0.085, 0.050), nham=0.05, alpha=0.72)
    N = Nut(m)
    kt = 256
    yy_, xx_ = np.mgrid[0:kt, 0:kt] / kt * 2 * math.pi
    r_ = np.random.default_rng(7)
    h = np.zeros((kt, kt))
    for _ in range(14):                                               # tổng sóng tần số nguyên → ảnh lặp liền mạch
        a_, b2 = r_.integers(-7, 8, 2)
        h += np.sin(a_ * xx_ + b2 * yy_ + r_.uniform(0, 6.3)) / max(1, math.hypot(a_, b2)) ** 1.2
    gx, gy = np.gradient(h)
    nv = np.stack([-gx * 1.6, -gy * 1.6, np.ones_like(h)], -1)
    nv /= np.linalg.norm(nv, axis=-1, keepdims=True)
    img = bpy.data.images.new('gon_song', kt, kt, alpha=False)
    img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(np.concatenate([nv * 0.5 + 0.5, np.ones((kt, kt, 1))], -1).astype(np.float32).ravel())
    img.pack()
    uv = N.moi('ShaderNodeUVMap', uv_map='UVMap')
    t = N.moi('ShaderNodeTexImage', image=img); N.noi(uv.outputs['UV'], t.inputs['Vector'])
    nm = N.moi('ShaderNodeNormalMap', uv_map='UVMap'); nm.inputs['Strength'].default_value = 0.6
    N.noi(t.outputs['Color'], nm.inputs['Color']); N.noi(nm.outputs['Normal'], N.b.inputs['Normal'])
    return m


VL = dict(
    dat=vl_dia_hinh(),
    nuoc=vl_nuoc(),
    vach=vl_lop_dat(),
    de=vlt.vat_lieu_go('DeGo', (0.085, 0.045, 0.025), toa_do='vat_the', co_van=2.5, nham=0.35),
    da=vl_nui_da(),
    cay=vl_tan_cay(),
    khung=vlt.vat_lieu_go('KhungGo', (0.20, 0.11, 0.05), toa_do='vat_the', co_van=2.5, nham=0.45),
    coc=vlt.vat_lieu_go('CocLim', (0.13, 0.08, 0.045), toa_do='vat_the', co_van=60, nham=0.8),
    co=vl_anh('CoPhuDauCoc', 'grass_ground', 0.03, bao_hoa=0.8, sang=0.9, nhuom=(0.85, 0.8, 0.5)),
    than_ng=vlt.vat_lieu_go('ThanThuyenNguyen', (0.11, 0.07, 0.042), toa_do='vat_the', co_van=45, nham=0.6),
    buom_ng=vl_buom_coi(),
    nep=vlt.vat_lieu_go('NepTre', (0.12, 0.085, 0.05), toa_do='vat_the', co_van=80, nham=0.7),
    co_ng=vat_lieu('CoNguyen', (0.10, 0.12, 0.30), nham=0.8, phat=0.15),
    than_v=vlt.vat_lieu_go('ThanThuyenViet', (0.34, 0.20, 0.10), toa_do='vat_the', co_van=60, nham=0.65),
    co_v=vat_lieu('CoDaiViet', (0.78, 0.06, 0.04), nham=0.7, phat=0.25),
    linh=vat_lieu('BoBinh', (0.22, 0.16, 0.10), nham=0.9),
    da_nguoi=vat_lieu('DaNguoi', (0.55, 0.38, 0.26), nham=0.7),
    be=vl_anh('BeCoKho', 'grass_ground', 0.025, bao_hoa=0.25, sang=1.3, nhuom=(1.0, 0.82, 0.48)),
    mt_v=vat_lieu('MuiTenDaiViet', (0.95, 0.06, 0.04), nham=0.5, phat=0.8),
    mt_ng=vat_lieu('MuiTenNguyen', (0.15, 0.40, 1.0), nham=0.5, phat=0.8),
    lua=vat_lieu('Lua', (1.0, 0.26, 0.02), nham=1.0, phat=4.0),
    lua2=vat_lieu('LuaLoi', (1.0, 0.62, 0.12), nham=1.0, phat=5.0),
    khoi=vat_lieu('Khoi', (0.16, 0.15, 0.14), nham=1.0, alpha=0.5),
    chu=vat_lieu('Chu', (1.0, 1.0, 1.0), nham=1.0, phat=1.5),
    chu_do=vat_lieu('ChuDo', (1.0, 0.55, 0.45), nham=1.0, phat=1.5),
    chu_xanh=vat_lieu('ChuXanh', (0.6, 0.8, 1.0), nham=1.0, phat=1.5),
)


# =====================================================================
# 3. HÀM DỰNG HÌNH
# =====================================================================
def hop(x0, x1, y0, y1, z0, z1, d, f, mi=0):
    """Thêm một hộp vào danh sách đỉnh d / mặt f; mỗi mặt kèm số thứ tự vật liệu mi."""
    b = len(d)
    d += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    for q in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        f.append((tuple(b + i for i in q), mi))


def non(cx, cy, z0, r, h, d, f, mi=0, canh=6, nghieng=(0.0, 0.0)):
    """Hình nón (chóp) – dùng cho cây, cọc, ngọn lửa."""
    b = len(d)
    for k in range(canh):
        a = 2 * math.pi * k / canh
        d.append((cx + r * math.cos(a), cy + r * math.sin(a), z0))
    d.append((cx + nghieng[0], cy + nghieng[1], z0 + h))
    f.append((tuple(b + k for k in range(canh - 1, -1, -1)), mi))
    for k in range(canh):
        f.append(((b + k, b + (k + 1) % canh, b + canh), mi))


def tao_mesh(ten, d, f, vls, uv=None, min=False):
    me = bpy.data.meshes.new(ten)
    me.from_pydata([tuple(map(float, v)) for v in d], [], [m for m, _ in f])
    for v in vls:
        me.materials.append(v)
    me.polygons.foreach_set('material_index', [mi for _, mi in f])
    if uv is not None:
        lop = me.uv_layers.new(name='UVMap')
        idx = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', idx)
        lop.data.foreach_set('uv', np.asarray(uv, np.float32)[idx].ravel())
    if min:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.update()
    return me


def vat_the(ten, me, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(ten, me)
    o.location = loc; o.rotation_euler = rot
    sc.collection.objects.link(o)
    return o


def khung(o, fr, loc=None, rot=None, scale=None):
    if loc is not None:
        o.location = loc; o.keyframe_insert('location', frame=fr)
    if rot is not None:
        o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=fr)
    if scale is not None:
        o.scale = scale if hasattr(scale, '__len__') else (scale,) * 3
        o.keyframe_insert('scale', frame=fr)


def hien(o, f_hien, f_an=None, nhanh=6):
    """Ẩn (scale 0) → hiện ở f_hien → (ẩn ở f_an)."""
    khung(o, 0, scale=0.0)
    khung(o, max(0, f_hien - nhanh), scale=0.0)
    khung(o, f_hien, scale=1.0)
    if f_an:
        khung(o, f_an, scale=1.0); khung(o, f_an + nhanh, scale=0.0)


# =====================================================================
# 4. ĐỊA HÌNH, KHUNG GỖ, MẶT NƯỚC, CÂY
# =====================================================================
def dinh_dia_hinh(x, y):
    """Một đỉnh địa hình: tọa độ, UV theo ảnh màu."""
    px, py = x / S + MX - CX0, MY - y / S - CY0
    pxi, pyi = min(max(int(round(px)), 0), NW - 1), min(max(int(round(py)), 0), NH - 1)
    return (x, y, float(CAO[pyi, pxi])), (px / (NW - 1), 1 - py / (NH - 1))


DAY_BAN = -0.30                                          # đáy lớp đất (vách cắt)
if TRON:
    # Lưới tròn: tâm + các vòng đồng tâm theo mép siêu elip
    NR, NT = 40, 164
    goc = np.linspace(0, 2 * math.pi, NT, endpoint=False)
    rb = np.array([ban_kinh_bien(g) for g in goc])
    dinh, uv = [], []
    for v, t in (dinh_dia_hinh(0.0, 0.0),):
        dinh.append(v); uv.append(t)
    for i in range(1, NR + 1):
        for j in range(NT):
            v, t = dinh_dia_hinh(rb[j] * i / NR * math.cos(goc[j]), rb[j] * i / NR * math.sin(goc[j]))
            dinh.append(v); uv.append(t)
    vt = lambda i, j: 1 + (i - 1) * NT + j % NT
    mat = [((0, vt(1, j), vt(1, j + 1)), 0) for j in range(NT)]
    for i in range(1, NR):
        for j in range(NT):
            mat.append(((vt(i, j), vt(i + 1, j), vt(i + 1, j + 1), vt(i, j + 1)), 0))
    vat_the('DiaHinh', tao_mesh('DiaHinh', dinh, mat, [VL['dat']], uv=uv, min=True))
    # Vách cắt lớp đất quanh mép + đế gỗ sẫm
    d, f, uvv = [], [], []
    for j in range(NT):
        x, y, z = dinh[vt(NR, j)]
        d += [(x, y, z), (x, y, DAY_BAN)]
        uvv += [(j / NT * 6, (z - DAY_BAN) / 0.45), (j / NT * 6, 0.0)]
    for j in range(NT):
        a, b = 2 * j, 2 * ((j + 1) % NT)
        f.append(((a + 1, b + 1, b, a), 0))
    vat_the('VachDat', tao_mesh('VachDat', d, f, [VL['vach']], uv=uvv))
    d, f = [], []
    for z, k in ((DAY_BAN + 0.005, 1.035), (DAY_BAN - 0.12, 1.06)):
        d += [(rb[j] * k * math.cos(goc[j]), rb[j] * k * math.sin(goc[j]), z) for j in range(NT)]
    f.append((tuple(range(NT)), 0)); f.append((tuple(range(2 * NT - 1, NT - 1, -1)), 0))
    for j in range(NT):
        f.append(((NT + j, NT + (j + 1) % NT, (j + 1) % NT, j), 0))
    vat_the('DeGo', tao_mesh('DeGo', d, f, [VL['de']]))
    d = [(rb[j] * 0.999 * math.cos(goc[j]), rb[j] * 0.999 * math.sin(goc[j]), 0.0) for j in range(NT)]
    mat_nuoc = vat_the('MatNuoc', tao_mesh('MatNuoc', d, [(tuple(range(NT)), 0)], [VL['nuoc']], uv=[(x * 2.5, y * 2.5) for x, y, _ in d]))
else:
    NX = 300
    NY = round(NX * NH / NW)
    gx = np.linspace(0, NW - 1, NX); gy = np.linspace(0, NH - 1, NY)
    GX, GY = np.meshgrid(gx, gy)
    GZ = CAO[GY.round().astype(int), GX.round().astype(int)]
    dinh = np.stack([(GX + CX0 - MX) * S, (MY - (GY + CY0)) * S, GZ], -1).reshape(-1, 3)
    uv = np.stack([GX / (NW - 1), 1 - GY / (NH - 1)], -1).reshape(-1, 2)
    mat = []
    for j in range(NY - 1):
        for i in range(NX - 1):
            a = j * NX + i
            mat.append(((a, a + NX, a + NX + 1, a + 1), 0))
    vat_the('DiaHinh', tao_mesh('DiaHinh', dinh, mat, [VL['dat']], uv=uv, min=True))

    d, f = [], []
    T = 0.22
    for x0, x1, y0, y1 in [(-HX - T, HX + T, -HY - T, -HY), (-HX - T, HX + T, HY, HY + T), (-HX - T, -HX, -HY, HY), (HX, HX + T, -HY, HY)]:
        hop(x0, x1, y0, y1, -0.45, 0.10, d, f)
    hop(-HX - T, HX + T, -HY - T, HY + T, -0.55, -0.40, d, f)
    vat_the('KhungSaBan', tao_mesh('KhungSaBan', d, f, [VL['khung']]))

    d, f = [], []
    hop(-HX, HX, -HY, HY, -0.004, 0.0, d, f)
    mat_nuoc = vat_the('MatNuoc', tao_mesh('MatNuoc', d, f, [VL['nuoc']], uv=[(x * 2.5, y * 2.5) for x, y, _ in d]))
khung(mat_nuoc, 0, loc=(0, 0, NUOC_LEN)); khung(mat_nuoc, F_RUT0, loc=(0, 0, NUOC_LEN))
khung(mat_nuoc, F_RUT1, loc=(0, 0, NUOC_RUT)); khung(mat_nuoc, KET, loc=(0, 0, NUOC_RUT))

_T = (1 + 5 ** 0.5) / 2
_ICO_D = np.array([(-1, _T, 0), (1, _T, 0), (-1, -_T, 0), (1, -_T, 0), (0, -1, _T), (0, 1, _T), (0, -1, -_T), (0, 1, -_T),
                   (_T, 0, -1), (_T, 0, 1), (-_T, 0, -1), (-_T, 0, 1)], float) / math.hypot(1, _T)
_ICO_F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
          (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]


def tan_cay(x, y, z0, r, cao, d, f, mi=0):
    """Một khóm tán cây: khối 20 mặt bóp méo ngẫu nhiên, đáy chìm vào đất (giống cây mô hình sa bàn thật)."""
    b = len(d)
    lech = rng.uniform(0.78, 1.18, 12)
    for (vx, vy, vz), k in zip(_ICO_D, lech):
        d.append((x + vx * r * k, y + vy * r * k, z0 + cao * 0.5 + vz * cao * 0.5 * k))
    for q in _ICO_F:
        f.append((tuple(b + i for i in q), mi))


d, f = [], []
so_cay = 160 if NHE else 1400
dem = thu = 0
while dem < so_cay and thu < 200000:
    thu += 1
    px, py = int(rng.integers(0, NW)), int(rng.integers(0, NH))
    x, y = w(px + CX0, py + CY0)
    if nuoc_bai[py, px] or DOC[py, px] > 0.9 or ngoai_khung(x, y) or dD[py, px] < 6:
        continue
    if N1[py, px] < 0.0 and rng.random() < 0.9:
        continue                                 # cây mọc thành mảng rừng (trùng mảng tán rừng vẽ trên mặt đất)
    h = float(CAO[py, px])
    r = rng.uniform(0.035, 0.06)
    for _ in range(int(rng.integers(1, 3))):    # 1–2 tán chụm lại thành khóm
        tan_cay(x + rng.normal(0, r * 0.5), y + rng.normal(0, r * 0.5), h - r * 0.3, r * rng.uniform(0.8, 1.1),
                r * rng.uniform(1.4, 2.0), d, f)
    dem += 1
vat_the('RungCay', tao_mesh('RungCay', d, f, [VL['cay']], min=True))

# Núi đá vôi dạng tháp, vách dựng đứng, đỉnh phủ cây (kiểu núi đá vùng Quảng Ninh – Hải Phòng)
d, f = [], []
for m in MOC:
    if m['loai'] != 'nui':
        continue
    cx, cy = w(m['x'], m['y'])
    if ngoai_khung(cx, cy):
        continue
    hm = m['cao'] * 0.009
    for k in range(int(2 + m['cao'] // 35)):
        ox, oy = (0.0, 0.0) if k == 0 else rng.normal(0, 0.10 + m['cao'] * 0.0012, 2)
        if ngoai_khung(cx + ox, cy + oy) or la_nuoc(cx + ox, cy + oy):
            continue
        cao_k = hm * (1.0 if k == 0 else rng.uniform(0.45, 0.8))
        r0 = (0.07 + m['cao'] * 0.0011) * (1.0 if k == 0 else rng.uniform(0.6, 0.9))
        z0 = cao_tai(cx + ox, cy + oy) - 0.03
        CANH = 11
        vong = [(0.0, 1.0), (0.2, 0.96), (0.45, 0.91), (0.68, 0.84), (0.86, 0.66), (1.0, 0.28)]
        b = len(d)
        lech = rng.uniform(0.80, 1.20, (len(vong), CANH)) * rng.uniform(0.85, 1.15, (1, CANH))   # sống đá dọc + hõm
        for q, (tz, tr) in enumerate(vong):
            for c in range(CANH):
                a = 2 * math.pi * c / CANH + q * 0.3
                d.append((cx + ox + r0 * tr * lech[q, c] * math.cos(a), cy + oy + r0 * tr * lech[q, c] * math.sin(a), z0 + cao_k * tz))
        for q in range(len(vong) - 1):
            for c in range(CANH):
                f.append(((b + q * CANH + c, b + q * CANH + (c + 1) % CANH, b + (q + 1) * CANH + (c + 1) % CANH, b + (q + 1) * CANH + c), 0))
        f.append((tuple(b + (len(vong) - 1) * CANH + c for c in range(CANH)), 0))
if d:
    vat_the('NuiDaVoi', tao_mesh('NuiDaVoi', d, f, [VL['da']]))


# =====================================================================
# 5. BÃI CỌC (đúng 3 vị trí khảo cổ)
# =====================================================================
d, f = [], []
diem_coc = {}
so_moi_bai = 100 if NHE else 220
for m in BAI_COC:
    cx, cy = w(m['x'], m['y'])
    tx, ty = w(*gan_nuoc_nhat(m['x'], m['y']))
    tam = ((cx + tx) / 2, (cy + ty) / 2)                     # giữa bãi bồi xưa và dòng nước
    ds = []
    thu = 0
    while len(ds) < so_moi_bai and thu < 20000:
        thu += 1
        x = tam[0] + rng.normal(0, 0.22); y = tam[1] + rng.normal(0, 0.22)
        if not la_nuoc(x, y) or any((x - a) ** 2 + (y - b) ** 2 < 0.03 ** 2 for a, b in ds[-40:]):
            continue
        ds.append((x, y))
        day = min(cao_tai(x, y), DAY_COC + 0.005)
        nghieng = 0 if rng.random() < 0.35 else math.radians(rng.uniform(30, 45))
        dai = rng.uniform(0.095, 0.112)                     # đầu cọc thấp hơn mực triều lên (0,02) để giặc không thấy
        # mũi cọc ngả về phía thượng nguồn (Bắc), đón thuyền rút xuống
        dx, dy = 0.0, dai * math.sin(nghieng)
        top_z = day + dai * math.cos(nghieng)
        non(x, y, day - 0.01, 0.014 if NHE else 0.0075, top_z - day + 0.01, d, f, mi=0, canh=4, nghieng=(dx, dy))
        if rng.random() < 0.5:
            non(x + dx * 0.8, y + dy * 0.8, top_z - 0.022, 0.008, 0.012, d, f, mi=1, canh=4)   # một số cọc còn cỏ phủ
    diem_coc[m['ten']] = (tam, ds)
    print(f"[sa_ban] {m['ten']}: {len(ds)} cọc")
vat_the('BaiCoc', tao_mesh('BaiCoc', d, f, [VL['coc'], VL['co']]))


# =====================================================================
# 6. THUYỀN (mỗi loại dựng 1 lần, các thuyền dùng chung lưới)
# =====================================================================
def mesh_thuyen_nguyen():
    d, f = [], []
    L, B = 0.20, 0.062
    N = 9
    for i in range(N):
        t = i / (N - 1); x = -L / 2 + L * t
        wd = B / 2 * (0.78 + 0.22 * math.sin(math.pi * min(1, t * 1.15)))
        if t > 0.86:
            wd *= 1 - (t - 0.86) * 2.4
        z = 0.018 + 0.012 * (1 - t) ** 2 + 0.006 * t ** 3
        for yy_, zz in [(-wd, z), (-wd * 0.8, -0.012), (0, -0.02), (wd * 0.8, -0.012), (wd, z)]:
            d.append((x, yy_, zz))
    for i in range(N - 1):
        for k in range(4):
            a = i * 5 + k
            f.append(((a, a + 1, a + 6, a + 5), 0))
    f.append((tuple(range(4, -1, -1)), 0)); f.append((tuple((N - 1) * 5 + k for k in range(5)), 0))
    f.append((tuple([i * 5 for i in range(N)] + [i * 5 + 4 for i in range(N - 1, -1, -1)]), 0))
    hop(-L / 2, -L / 2 + 0.055, -B * 0.36, B * 0.36, 0.02, 0.05, d, f, 0)                 # lầu đuôi
    for mx, cao, rb in [(-0.01, 0.17, 0.085), (0.055, 0.13, 0.065)]:                    # 2 cột buồm, buồm nẹp tre
        hop(mx - 0.003, mx + 0.003, -0.003, 0.003, 0.015, cao, d, f, 2)
        hop(mx - 0.0015, mx + 0.0015, -rb / 2, rb / 2, cao * 0.35, cao * 0.97, d, f, 1)
        for k in range(5):
            z = cao * 0.35 + cao * 0.62 * (k + 0.5) / 5
            hop(mx - 0.0025, mx + 0.0025, -rb / 2 - 0.003, rb / 2 + 0.003, z - 0.0015, z + 0.0015, d, f, 2)
    return tao_mesh('ThuyenNguyen', d, f, [VL['than_ng'], VL['buom_ng'], VL['nep']])


def mesh_co(vl, ten, cao=0.09, rong=0.035):
    d, f = [], []
    hop(-0.0015, 0.0015, -0.0015, 0.0015, 0.0, cao, d, f, 0)
    hop(-rong - 0.0015, -0.0015, -0.001, 0.001, cao - 0.025, cao, d, f, 1)
    return tao_mesh(ten, d, f, [VL['nep'], vl])


def mesh_thuyen_viet():
    d, f = [], []
    L, B = 0.11, 0.026
    N = 7
    for i in range(N):
        t = i / (N - 1); x = -L / 2 + L * t
        wd = B / 2 * max(0.1, math.sin(math.pi * t)) ** 0.7
        z = 0.008 + 0.006 * abs(2 * t - 1) ** 3
        for yy_, zz in [(-wd, z), (0, -0.012), (wd, z)]:
            d.append((x, yy_, zz))
    for i in range(N - 1):
        for k in range(2):
            a = i * 3 + k
            f.append(((a, a + 1, a + 4, a + 3), 0))
    f.append((tuple([i * 3 for i in range(N)] + [i * 3 + 2 for i in range(N - 1, -1, -1)]), 0))
    for k in range(4):                                                    # mái chèo
        x = -0.03 + k * 0.02
        hop(x - 0.0015, x + 0.0015, -0.035, 0.035, 0.0, 0.002, d, f, 0)
    hop(-0.035, -0.033, -0.0012, 0.0012, 0.005, 0.07, d, f, 0)            # cán cờ
    hop(-0.062, -0.035, -0.001, 0.001, 0.045, 0.07, d, f, 1)              # cờ đỏ
    return tao_mesh('ThuyenViet', d, f, [VL['than_v'], VL['co_v']])


def mesh_be_lua():
    d, f = [], []
    hop(-0.035, 0.035, -0.02, 0.02, -0.004, 0.008, d, f, 0)
    for k in range(3):
        non(-0.02 + k * 0.02, 0, 0.006, 0.014, 0.02, d, f, mi=0, canh=5)  # đống cỏ khô, củi
    return tao_mesh('BeLua', d, f, [VL['be']])


def mesh_lua():
    """Đám lửa: nhiều lưỡi lửa cam nghiêng lệch nhau, lõi vàng thấp (không dựng 1 chóp nhọn kẻo trông như đầu cọc)."""
    d, f = [], []
    r_ = np.random.default_rng(9)
    for k in range(7):
        a = 2 * math.pi * k / 7 + r_.uniform(-0.3, 0.3); rr = r_.uniform(0.008, 0.02)
        x, y = rr * math.cos(a), rr * math.sin(a)
        h = r_.uniform(0.045, 0.085)
        non(x, y, 0, r_.uniform(0.012, 0.018), h, d, f, mi=0, canh=5, nghieng=(x * 0.8 + r_.normal(0, 0.008), y * 0.8 + r_.normal(0, 0.008)))
    non(0, 0, 0, 0.026, 0.035, d, f, mi=1, canh=7)
    return tao_mesh('Lua', d, f, [VL['lua'], VL['lua2']])


def mesh_khoi_be():
    me = bpy.data.meshes.new('KhoiBe')
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.03); bm.to_mesh(me); bm.free()
    for pl in me.polygons:
        pl.use_smooth = True
    me.materials.append(VL['khoi'])
    return me


ME_NG, ME_V, ME_BE, ME_LUA, ME_KHOI_BE = mesh_thuyen_nguyen(), mesh_thuyen_viet(), mesh_be_lua(), mesh_lua(), mesh_khoi_be()
ME_CO_NG = mesh_co(VL['co_ng'], 'CoNguyen', 0.20, 0.05)
ME_CO_V_BAT = mesh_co(VL['co_v'], 'CoDaiVietCamLen', 0.20, 0.05)
PHONG = 1.5 if NHE else 1.0                    # bản nhẹ: phóng to thuyền để nhìn rõ trên hologram
if PHONG != 1.0:
    import mathutils
    for _me in (ME_NG, ME_V, ME_BE, ME_LUA, ME_CO_NG, ME_CO_V_BAT, ME_KHOI_BE):
        _me.transform(mathutils.Matrix.Scale(PHONG, 4))


# ---- Đường đi theo lòng sông: máy tự dò trên mặt nạ nước (A*), ưu tiên đi giữa dòng ----
# Mặt nạ nước toàn ảnh (kể cả bãi bồi nối ra các bãi cọc), để thuyền không bao giờ cắt qua đất.
NUOC_TOAN = MAT_NA.copy()
NUOC_TOAN[CY0:CY1, CX0:CX1] |= bai
_TY, _TX = np.nonzero(NUOC_TOAN)


def _do_sau(m, tran=30):
    """Khoảng cách (điểm ảnh) từ mỗi ô nước tới bờ gần nhất, tính bằng bào mòn dần."""
    d = np.zeros(m.shape, np.float32); cur = m.copy()
    for _ in range(tran):
        if not cur.any():
            break
        d += cur
        e = cur.copy()
        e[1:] &= cur[:-1]; e[:-1] &= cur[1:]; e[:, 1:] &= cur[:, :-1]; e[:, :-1] &= cur[:, 1:]
        cur = e
    return d


# chi phí mỗi bước: giữa dòng rẻ, sát bờ đắt, trên cạn rất đắt (chỉ dùng khi bất khả kháng)
_GIA = np.where(NUOC_TOAN, 1.0 + 10.0 / (1.0 + _do_sau(NUOC_TOAN)), 400.0).ravel().tolist()


def _ve_nuoc_px(px, py):
    px, py = int(round(px)), int(round(py))
    if 0 <= px < W0 and 0 <= py < H0 and NUOC_TOAN[py, px]:
        return px, py
    i = np.argmin((_TX - px) ** 2 + (_TY - py) ** 2)
    return int(_TX[i]), int(_TY[i])


def tim_duong_px(a, b):
    """A* trên mặt nạ nước (điểm ảnh gốc) từ a tới b; trả về danh sách điểm ảnh đã làm mượt."""
    import heapq
    a, b = _ve_nuoc_px(*a), _ve_nuoc_px(*b)
    dau, dich = a[1] * W0 + a[0], b[1] * W0 + b[0]
    g = {dau: 0.0}; cha = {dau: -1}; mo = [(0.0, dau)]; xong = set()
    LANG = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
    while mo:
        _, u = heapq.heappop(mo)
        if u == dich:
            break
        if u in xong:
            continue
        xong.add(u)
        ux, uy = u % W0, u // W0
        for dx, dy, l in LANG:
            vx, vy = ux + dx, uy + dy
            if 0 <= vx < W0 and 0 <= vy < H0:
                v = vy * W0 + vx
                ng = g[u] + l * _GIA[v]
                if ng < g.get(v, 1e18):
                    g[v] = ng; cha[v] = u
                    heapq.heappush(mo, (ng + math.hypot(vx - b[0], vy - b[1]), v))
    ds, u = [], dich
    while u != -1 and u in cha:
        ds.append((u % W0, u // W0)); u = cha[u]
    ds = np.array(ds[::-1], float)
    if len(ds) > 9:                                    # làm mượt, nhưng điểm nào trượt lên cạn thì giữ điểm gốc
        k = np.ones(9) / 9
        m = np.c_[np.convolve(np.pad(ds[:, 0], 4, mode='edge'), k, 'valid'),
                  np.convolve(np.pad(ds[:, 1], 4, mode='edge'), k, 'valid')]
        ok = NUOC_TOAN[np.clip(m[:, 1].round().astype(int), 0, H0 - 1), np.clip(m[:, 0].round().astype(int), 0, W0 - 1)]
        ds[ok] = m[ok]
    return ds


def chia_deu(ds, so):
    """Lấy 'so' điểm cách đều theo chiều dài dọc một dãy điểm."""
    if len(ds) < 2:
        return np.repeat(ds[:1], so, axis=0)
    l = np.r_[0, np.cumsum(np.hypot(*np.diff(ds, axis=0).T))]
    t = np.linspace(0, l[-1], so)
    return np.c_[np.interp(t, l, ds[:, 0]), np.interp(t, l, ds[:, 1])]


def px_toan(pos):
    """Tọa độ thế giới → điểm ảnh mặt nạ gốc."""
    return pos[0] / S + MX, MY - pos[1] / S


def duong_nuoc(a, b, so):
    """Đường thủy giữa hai điểm thế giới, 'so' điểm cách đều."""
    return np.array([w(*q) for q in chia_deu(tim_duong_px(px_toan(a), px_toan(b)), so)], float)


def duong_song(diem_px, so=240):
    """Dò lòng sông qua các mốc; mỗi chặng giữa hai mốc có số điểm bằng nhau (giữ ý nghĩa của tỉ lệ s)."""
    moi = so // (len(diem_px) - 1)
    ra = []
    for a, b in zip(diem_px, diem_px[1:]):
        ra += [w(*q) for q in chia_deu(tim_duong_px(a, b), moi + 1)[:-1]]
    ra.append(w(*_ve_nuoc_px(*diem_px[-1])))
    return np.array(ra, float)


SONG_CHINH = duong_song([(470, 0), (470, 80), (474, 160), (478, 240), (482, 300), (488, 350), (490, 420),
                         (482, 500), (458, 580), (425, 660), (405, 740), (415, 815)])
SONG_GIA = duong_song([(175, 232), (260, 245), (340, 262), (410, 275), (470, 290)])


def tren_duong(duong, s):
    """Vị trí và hướng tại tỉ lệ s (0..1) dọc đường."""
    s = min(max(s, 0), 0.9999) * (len(duong) - 1)
    i = int(s); t = s - i
    a, b = duong[i], duong[min(i + 1, len(duong) - 1)]
    return a + (b - a) * t, math.atan2(b[1] - a[1], b[0] - a[0] + 1e-9)


def lech_ngang(pos, goc, lech, mep=0.07 if not NHE else 0.09):
    """Dịch thuyền sang ngang so với tim sông, nhưng không vượt quá bờ (chừa mép cho thân thuyền)."""
    n = np.array([-math.sin(goc), math.cos(goc)])
    huong = 1.0 if lech >= 0 else -1.0
    duoc = 0.0
    while duoc < abs(lech) and la_nuoc(*(pos + huong * (duoc + 0.02 + mep) * n)):
        duoc += 0.02
    return pos + huong * min(abs(lech), duoc) * n


def dat_thuyen(o, fr, pos, goc, z, nghieng=(0, 0)):
    khung(o, fr, loc=(float(pos[0]), float(pos[1]), z), rot=(nghieng[0], nghieng[1], goc))


# ---- Đoàn thuyền Nguyên: theo sông xuống, mắc cọc khi triều rút ----
so_ng = 30 if NHE else 72
ten_bai = list(diem_coc)
dich_den = []
for i in range(so_ng):
    if i % 4 == 3:
        # một phần mắc lại ở khúc sông chính (hậu quân bị chặn)
        pos, g = tren_duong(SONG_CHINH, rng.uniform(0.30, 0.42))
        pos = lech_ngang(pos, g, rng.uniform(-0.35, 0.35))
    else:
        tam, ds = diem_coc[ten_bai[i % 3]]
        pos = np.array(ds[rng.integers(len(ds))]) + rng.normal(0, 0.12, 2)
    dich_den.append(ve_nuoc(pos))

thuyen_ng = []
for i in range(so_ng):
    o = vat_the(f'ThuyenNguyen_{i}', ME_NG)
    co = vat_the(f'CoNguyen_{i}', ME_CO_NG, loc=(-0.075 * PHONG, 0, 0.04 * PHONG)); co.parent = o
    hang, cot = divmod(i, 6)                          # đội hình 6 thuyền một hàng ngang
    lech = (cot - 2.5) * 0.16 + rng.uniform(-0.03, 0.03)
    for fr in range(0, F_TOI + 1, 5):
        s = 0.05 + 0.40 * (fr / F_TOI) ** 0.9 - hang * 0.016
        pos, g = tren_duong(SONG_CHINH, max(s, 0.0))
        pos = lech_ngang(pos, g, lech)
        dat_thuyen(o, fr, pos, g, NUOC_LEN)
    pos_cuoi = dich_den[i]
    # tản vào bãi cọc lúc nước còn lớn – đi theo đường thủy dò tự động, không cắt qua đất
    lo = duong_nuoc(pos, pos_cuoi, 11)
    for q in range(1, 10):
        d = lo[q + 1] - lo[q - 1]
        dat_thuyen(o, F_TOI + q * (F_RUT0 - F_TOI) // 10, lo[q], math.atan2(d[1], d[0]), NUOC_LEN)
    g_cuoi = tren_duong(SONG_CHINH, 0.42)[1] + rng.uniform(-0.6, 0.6)
    dat_thuyen(o, F_RUT0, pos_cuoi, g_cuoi, NUOC_LEN)
    ng = (rng.uniform(0.12, 0.3) * rng.choice([-1, 1]), rng.uniform(-0.15, 0.15))
    z_mac = max(cao_tai(*pos_cuoi), DAY_COC) + 0.025
    dat_thuyen(o, F_RUT1, pos_cuoi, g_cuoi + rng.uniform(-0.2, 0.2), z_mac, ng)   # triều rút: mắc cọc, nghiêng
    thuyen_ng.append((o, co, pos_cuoi, z_mac, ng))


# ---- Thuyền Đại Việt theo từng cánh quân ----
def doan_thuyen(ten, so, lo_trinh, rong=0.3):
    """lo_trinh: [(khung, đường, s)] – s là tỉ lệ dọc đường."""
    ds = []
    for n in range(so):
        o = vat_the(f'{ten}_{n}', ME_V)
        lech = rng.uniform(-rong, rong); tre = rng.uniform(-0.02, 0.02)
        moc = []
        for (f0, d0, s0), (f1, d1, s1) in zip(lo_trinh, lo_trinh[1:]):   # chia nhỏ từng chặng để đi bám lòng sông
            buoc = max(1, (f1 - f0) // 12)
            moc += [(f0 + (f1 - f0) * q // buoc, d0, s0 + (s1 - s0) * q / buoc) for q in range(buoc)]
        moc.append(lo_trinh[-1])
        for fr, duong, s in moc:
            pos, g = tren_duong(duong, s + tre)
            pos = ve_nuoc(lech_ngang(pos, g, lech))
            z = NUOC_LEN if fr <= F_RUT0 else max(NUOC_RUT, min(NUOC_LEN, cao_tai(*pos) + 0.015))
            dat_thuyen(o, fr, pos, g, z)
        ds.append(o)
    return ds


k = 0.4 if NHE else 1.0
# Nguyễn Khoái: khiêu chiến phía trên bãi cọc, giả thua rút xuống phía dưới, rồi quay lại đánh
doan_thuyen('NguyenKhoai', int(24 * k), [(0, SONG_CHINH, 0.30), (60, SONG_CHINH, 0.30), (F_TOI, SONG_CHINH, 0.62),
                                         (F_DANH, SONG_CHINH, 0.62), (F_BAT, SONG_CHINH, 0.47), (KET, SONG_CHINH, 0.47)])
# Trần Hưng Đạo: từ Điền Công (phía trên sông) đánh xuống sau lưng địch
doan_thuyen('TranHungDao', int(24 * k), [(0, SONG_CHINH, 0.0), (F_RUT1 - 60, SONG_CHINH, 0.0), (F_BAT, SONG_CHINH, 0.33),
                                         (KET, SONG_CHINH, 0.33)])
# Hai vua Trần: từ Hiệp Sơn theo sông Giá ra, đánh phía sau
doan_thuyen('HaiVuaTran', int(24 * k), [(0, SONG_GIA, 0.0), (F_RUT1 - 40, SONG_GIA, 0.0), (F_BAT, SONG_GIA, 0.95),
                                        (KET, SONG_GIA, 0.95)], rong=0.12)

# Bè lửa: thả từ phía trên, trôi theo triều rút vào đám thuyền mắc cọc
for n in range(6 if NHE else 14):
    o = vat_the(f'BeLua_{n}', ME_BE)
    ngon = vat_the(f'LuaBe_{n}', ME_LUA); ngon.parent = o; ngon.location = (0, 0, 0.005)
    j = int(rng.integers(len(dich_den)))
    dich = dich_den[j]
    s0 = 0.30
    while s0 < 0.6 and ngoai_khung(*tren_duong(SONG_CHINH, s0)[0]):   # bản nhẹ: thả bè ngay trong sa bàn, không trôi từ ngoài mép vào
        s0 += 0.01
    bd, g0 = tren_duong(SONG_CHINH, s0 + (0.03 if NHE else 0.0))
    bd = ve_nuoc(lech_ngang(bd, g0, rng.uniform(-0.3, 0.3)))
    fr = F_DANH - 4                                  # lửa bập bùng
    while fr < KET:
        khung(ngon, fr, scale=(rng.uniform(0.8, 1.2), rng.uniform(0.8, 1.2), rng.uniform(0.75, 1.35)))
        fr += 6
    for q in range(2):                               # cột khói bốc lên
        kh = vat_the(f'KhoiBe_{n}_{q}', ME_KHOI_BE); kh.parent = o
        khung(kh, 0, loc=(0, 0, 0.06 + q * 0.07), scale=0.8 + q * 0.7)
        fr = int(rng.integers(0, 12))
        while fr < KET:
            khung(kh, fr, loc=(float(rng.normal(0, 0.01)), float(rng.normal(0, 0.01)), 0.06 + q * 0.07 + float(rng.uniform(0, 0.02))),
                  scale=(0.8 + q * 0.7) * float(rng.uniform(0.85, 1.2)))
            fr += 12
    hien(o, F_DANH - 10)
    khung(o, F_DANH - 10, loc=(float(bd[0]), float(bd[1]), NUOC_RUT + 0.01))
    den = ve_nuoc(dich + rng.normal(0, 0.04, 2))
    f_den = F_LUA + int(rng.integers(0, 40))
    lo = duong_nuoc(bd, den, 13)                     # trôi theo lòng lạch tới chỗ thuyền mắc cọc
    for q in range(1, 12):
        khung(o, F_DANH - 10 + q * (f_den - F_DANH + 10) // 12, loc=(float(lo[q][0]), float(lo[q][1]), NUOC_RUT + 0.01))
    khung(o, f_den, loc=(float(den[0]), float(den[1]), max(NUOC_RUT, cao_tai(*dich)) + 0.012))
    khung(o, KET, scale=1.0)

# ---- Lửa cháy thuyền Nguyên, khói, thuyền chìm; cờ Đại Việt cắm lên thuyền bị bắt ----
for i, (o, co, pos, z_mac, ng) in enumerate(thuyen_ng):
    if i % 3 == 0:
        ngon = vat_the(f'LuaThuyen_{i}', ME_LUA); ngon.parent = o
        ngon.location = (float(rng.uniform(-0.05, 0.05)), 0, 0.02)
        bd = F_LUA + 20 + int(rng.integers(0, 60))
        khung(ngon, 0, scale=0.0); khung(ngon, bd, scale=0.0)
        fr = bd + 6
        while fr < KET:
            khung(ngon, fr, scale=(rng.uniform(1.4, 2.0), rng.uniform(1.4, 2.0), rng.uniform(1.6, 2.6)))
            fr += 16 if NHE else 8
        if i % 2 == 0:                                   # một số thuyền cháy rồi chìm
            khung(o, bd + 90, loc=(float(pos[0]), float(pos[1]), z_mac), rot=(ng[0], ng[1], o.rotation_euler.z))
            khung(o, bd + 160, loc=(float(pos[0]), float(pos[1]), z_mac - 0.04), rot=(ng[0] * 2.2, ng[1] * 2, o.rotation_euler.z))
        if not NHE:
            for q in range(3):                           # cột khói
                me = bpy.data.meshes.new(f'Khoi_{i}_{q}')
                bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.035); bm.to_mesh(me); bm.free()
                me.materials.append(VL['khoi'])
                kh = vat_the(f'Khoi_{i}_{q}', me)
                t0 = bd + 10 + q * 25
                khung(kh, 0, loc=(float(pos[0]), float(pos[1]), z_mac + 0.05), scale=0.0)
                khung(kh, t0, loc=(float(pos[0]), float(pos[1]), z_mac + 0.05), scale=0.0)
                khung(kh, KET, loc=(float(pos[0]) + 0.25, float(pos[1]) + 0.1, z_mac + 0.5 + q * 0.1), scale=3.2 + q)
    else:
        cv = vat_the(f'CoBatThuyen_{i}', ME_CO_V_BAT, loc=(-0.075 * PHONG, 0, 0.04 * PHONG)); cv.parent = o
        fb = F_BAT + int(rng.integers(0, 80))
        khung(co, 0, scale=1.0); khung(co, fb, scale=1.0); khung(co, fb + 8, scale=0.0); khung(co, KET, scale=0.0)
        khung(cv, 0, scale=0.0); khung(cv, fb + 8, scale=0.0); khung(cv, fb + 16, scale=1.0); khung(cv, KET, scale=1.0)
    khung(o, KET, loc=o.location[:], rot=o.rotation_euler[:])


# ---- Bộ binh mai phục: Tràng Kênh, đảo Hà Nam, Yên Giang (khối quân + cờ, mọc lên khi đánh) ----
def mesh_khoi_quan():
    """Một toán bộ binh: các người lính nhỏ (thân áo, đầu, cây giáo) đứng lệch hàng + một lá cờ."""
    d, f = [], []
    r_ = np.random.default_rng(5)
    for a in range(4):
        for b in range(3):
            x, y = -0.045 + a * 0.03 + r_.normal(0, 0.004), -0.03 + b * 0.03 + r_.normal(0, 0.004)
            non(x, y, 0.0, 0.0075, 0.026, d, f, mi=0, canh=5)                     # thân áo dài
            non(x, y, 0.019, 0.0045, 0.012, d, f, mi=3, canh=5)                    # đầu
            hop(x + 0.006, x + 0.0072, y - 0.0006, y + 0.0006, 0.0, 0.05, d, f, 1)  # giáo
    hop(-0.002, 0.002, -0.002, 0.002, 0, 0.12, d, f, 1)
    hop(-0.045, -0.002, -0.001, 0.001, 0.085, 0.12, d, f, 2)
    return tao_mesh('KhoiQuan', d, f, [VL['linh'], VL['nep'], VL['co_v'], VL['da_nguoi']])


ME_QUAN = mesh_khoi_quan()
for ten, (px, py), so in [('BoBinhTrangKenh', (420, 250), 8), ('PhucBinhHaNam', (612, 470), 8), ('BoBinhYenGiang', (585, 330), 5)]:
    dat_duoc = 0; thu = 0
    while dat_duoc < so and thu < 2000:
        thu += 1
        x, y = w(px + rng.normal(0, 14), py + rng.normal(0, 14))
        if la_nuoc(x, y) or ngoai_khung(x, y):
            continue
        o = vat_the(f'{ten}_{dat_duoc}', ME_QUAN, loc=(x, y, cao_tai(x, y)), rot=(0, 0, float(rng.uniform(0, 6.3))))
        hien(o, F_DANH - 20 + dat_duoc * 4)
        khung(o, KET, scale=1.0)
        dat_duoc += 1


# =====================================================================
# 7. MŨI TÊN (mọc dần từng đoạn)
# =====================================================================
def mui_ten(ten, diem_px, vl, bat_dau, an=None, rong=0.09, net_dut=False, so_doan=16):
    t = np.linspace(0, 1, so_doan + 2)
    if isinstance(diem_px, np.ndarray):                 # đường cho sẵn (bám dòng sông): chia đều theo chiều dài
        dl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(diem_px, axis=0), axis=1))])
        duong = np.stack([np.interp(t * dl[-1], dl, diem_px[:, 0]), np.interp(t * dl[-1], dl, diem_px[:, 1])], -1)
    else:
        P = np.array([w(x, y) for x, y in diem_px])
        duong = np.array([(1 - u) ** 2 * P[0] + 2 * (1 - u) * u * P[1] + u * u * P[-1] for u in t])   # cong bậc 2
    for i in range(so_doan + 1):
        if net_dut and i % 2 == 1 and i < so_doan:
            continue
        a, b = duong[i], duong[i + 1]
        if ngoai_khung(*a) or ngoai_khung(*b):
            continue
        z = max(cao_tai(*a), NUOC_LEN) + 0.30
        dv = b - a; L = float(np.linalg.norm(dv)) + 1e-9; u_ = dv / L; n_ = np.array([-u_[1], u_[0]])
        if i == so_doan:
            v = [(-n_ * rong * 1.9), (n_ * rong * 1.9), (u_ * L * 2.2)]
        else:
            r0 = rong * (0.6 + 0.4 * i / so_doan); r1 = rong * (0.6 + 0.4 * (i + 1) / so_doan)
            v = [(-n_ * r0), (n_ * r0), (u_ * L * 1.02 + n_ * r1), (u_ * L * 1.02 - n_ * r1)]
        nv = len(v)
        d = [(x, y, 0.0) for x, y in v] + [(x, y, 0.03) for x, y in v]
        f = [(tuple(range(nv - 1, -1, -1)), 0), (tuple(range(nv, 2 * nv)), 0)]
        for q in range(nv):
            f.append(((q, (q + 1) % nv, nv + (q + 1) % nv, nv + q), 0))
        o = vat_the(f'{ten}_{i}', tao_mesh(f'{ten}_{i}', d, f, [vl]), loc=(float(a[0]), float(a[1]), z))
        fr = bat_dau + i * 3
        khung(o, 0, scale=0.0); khung(o, fr, scale=0.0); khung(o, fr + 4, scale=1.0)
        if an:
            khung(o, an, scale=1.0); khung(o, an + 6, scale=0.0)
        khung(o, KET, scale=0.0 if an else 1.0)


# Thủy quân Nguyên rút theo sông xuống (xanh, nét đứt) – hiện lúc nhử địch, tắt khi quân Trần phản công
mui_ten('MuiNguyen', [(470, 20), (478, 170), (492, 330)], VL['mt_ng'], 30, an=F_DANH - 10, net_dut=True)
# 5 cánh quân Đại Việt (đỏ)
def doan_duong(duong, s0, s1, so=60):
    return np.array([tren_duong(duong, s)[0] for s in np.linspace(s0, s1, so)])


MUI_VIET = [   # (tên, đường đi, nhãn, điểm ảnh đặt nhãn)
    ('MuiTranHungDao', doan_duong(SONG_CHINH, 0.0, 0.30), 'Trần Hưng Đạo\n(Điền Công)', (500, 15)),
    ('MuiHaiVua', doan_duong(SONG_GIA, 0.0, 0.92), 'Hai vua Trần\n(từ Hiệp Sơn)', (185, 215)),
    ('MuiTrangKenh', [(400, 215), (440, 280), (478, 300)], 'Bộ binh\nTràng Kênh', (400, 205)),
    ('MuiNguyenKhoai', doan_duong(SONG_CHINH, 0.88, 0.47), 'Nguyễn Khoái', (420, 760)),
    ('MuiHaNam', [(640, 520), (590, 470), (545, 440)], 'Phục binh\nđảo Hà Nam', (650, 530)),
]
for n, (ten, diem_px, _, _) in enumerate(MUI_VIET):
    mui_ten(ten, diem_px, VL['mt_v'], F_DANH + n * 14)


# =====================================================================
# 8. XUẤT: MÔ HÌNH NHẸ (.glb) hoặc VIDEO / ẢNH
# =====================================================================
def sua_tren_can(vong=3, buoc=2):
    """Chỗ nào thuyền (giữa hai khóa) lấn lên cạn thì chèn thêm khóa kéo nó về lòng nước gần nhất."""
    nhom = ('ThuyenNguyen_', 'NguyenKhoai_', 'TranHungDao_', 'HaiVuaTran_', 'BeLua_')
    ds = [o for o in sc.objects if o.parent is None and o.name.startswith(nhom)]
    for _ in range(vong):
        can = []
        for fr in range(0, KET + 1, buoc):
            sc.frame_set(fr)
            for o in ds:
                x, y, z = o.matrix_world.translation
                if o.scale.x > 0.01 and not ngoai_khung(x, y) and not la_nuoc(x, y):
                    can.append((o, fr, ve_nuoc((x, y)), z))
        if not can:
            break
        for o, fr, q, z in can:
            o.location = (float(q[0]), float(q[1]), z)
            o.keyframe_insert('location', frame=fr)
    sc.frame_set(0)


def kiem_tra_tren_can():
    """Rà mọi thuyền, bè lửa mỗi 6 khung: đếm số lần tâm thuyền nằm trên đất (phải bằng 0)."""
    nhom = ('ThuyenNguyen_', 'NguyenKhoai_', 'TranHungDao_', 'HaiVuaTran_', 'BeLua_')
    ds = [o for o in sc.objects if o.parent is None and o.name.startswith(nhom)]
    loi = []
    for fr in range(0, KET + 1, 6):
        sc.frame_set(fr)
        for o in ds:
            x, y, _ = o.matrix_world.translation
            if o.scale.x > 0.01 and not ngoai_khung(x, y) and not la_nuoc(x, y):
                loi.append((o.name, fr))
    from collections import Counter; print(f"[sa_ban] KIỂM TRA: {len(loi)} lần thuyền nằm trên cạn", Counter(n.split("_")[0] for n, _ in loi), Counter(f for _, f in loi).most_common(8))
    sc.frame_set(0)


sua_tren_can()
kiem_tra_tren_can()
if os.environ.get('SA_BAN_DO'):
    for ten, d in (('CHINH', SONG_CHINH), ('GIA', SONG_GIA)):
        print('[do]', ten, ''.join('.' if ngoai_khung(*tren_duong(d, q / 100)[0]) else ('~' if la_nuoc(*tren_duong(d, q / 100)[0]) else '#') for q in range(100)))
tam_giac = sum(sum(len(pl.vertices) - 2 for pl in o.data.polygons) for o in sc.objects if o.type == 'MESH')
print(f'[sa_ban] {len(sc.objects)} vật thể, khoảng {tam_giac} tam giác')

if NHE:
    # Thuyền đi ngoài phạm vi sa bàn bản nhẹ thì ẩn đi (scale 0), vào trong khung mới hiện
    nhom = ('ThuyenNguyen_', 'NguyenKhoai_', 'TranHungDao_', 'HaiVuaTran_')
    cac_thuyen = [o for o in sc.objects if o.parent is None and o.name.startswith(nhom)]
    trang = {o.name: [] for o in cac_thuyen}
    for fr in range(0, KET + 1, 6):
        sc.frame_set(fr)
        for o in cac_thuyen:
            x, y, _ = o.matrix_world.translation
            trang[o.name].append((fr, ngoai_khung(x, y)))
    for o in cac_thuyen:
        truoc = None
        for fr, ngoai in trang[o.name]:
            if ngoai != truoc:
                if truoc is not None:
                    khung(o, max(fr - 1, 0), scale=0.0 if truoc else 1.0)
                khung(o, fr, scale=0.0 if ngoai else 1.0)
                truoc = ngoai
    for o in sc.objects:
        ad = o.animation_data
        if ad and ad.action:
            for fc in getattr(ad.action, 'fcurves', []):
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'
    # ---- Nướng vật liệu ảnh thật về vài ảnh gọn cho glTF (Pi 4 vẽ nhẹ mà vẫn giống thật) ----
    sc.frame_set(0)
    TINH = ('DiaHinh', 'NuiDaVoi', 'RungCay', 'BaiCoc', 'VachDat', 'DeGo')
    dong = [o for o in sc.objects if o.name not in TINH]          # nước, thuyền, cờ, lửa, quân: không in bóng khi nướng
    vlt.nuong_tai_cho(sc.objects['DiaHinh'], 2048, mau_ao=32, uv_san='UVMap', an=dong, ao_xa=0.25, ten='DiaHinh', ti_le_ao=0.9)
    bpy.ops.object.select_all(action='DESELECT')
    for t in TINH[1:]:
        if t in sc.objects:
            sc.objects[t].select_set(True)
    bpy.context.view_layer.objects.active = sc.objects['VachDat']
    bpy.ops.object.join()
    gop = bpy.context.view_layer.objects.active
    gop.name = 'SaBanTinh'
    vlt.nuong_tai_cho(gop, 2048, mau_ao=32, an=dong, ao_xa=0.15, ten='SaBanTinh', nham=False)
    for me_, kt in ((ME_NG, 512), (ME_V, 256), (ME_BE, 256)):    # lưới dùng chung: nướng 1 lần trên bản sao tạm đặt xa
        tam = bpy.data.objects.new('_tam_' + me_.name, me_)
        sc.collection.objects.link(tam)
        tam.location = (0, 0, 50)
        vlt.nuong_tai_cho(tam, kt, mau_ao=16, an=[o for o in sc.objects if o is not tam], ao_xa=0.05, ten=me_.name, nham=False)
        bpy.data.objects.remove(tam)
    tam_giac = sum(sum(len(pl.vertices) - 2 for pl in o.data.polygons) for o in sc.objects if o.type == 'MESH')
    print(f'[sa_ban] sau khi nướng: khoảng {tam_giac} tam giác')
    tham_so = dict(filepath=RA, export_format='GLB', export_apply=True, export_yup=True, export_animations=True,
                   export_frame_range=True, export_force_sampling=True, export_optimize_animation_size=True,
                   export_image_format='JPEG', export_jpeg_quality=88)
    try:
        bpy.ops.export_scene.gltf(**tham_so, export_animation_mode='SCENE')
    except TypeError:
        bpy.ops.export_scene.gltf(**tham_so)
    print('[sa_ban] đã xuất', RA)
    sys.exit(0)

# ---- Chữ (font Arial của Windows có đủ dấu tiếng Việt) ----
FONT = None
for duong_font in ('C:/Windows/Fonts/arialbd.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
    if os.path.exists(duong_font):
        FONT = bpy.data.fonts.load(duong_font)
        break


def chu(ten, noi_dung, co, vl, loc=(0, 0, 0)):
    cu = bpy.data.curves.new(ten, 'FONT')
    cu.body = noi_dung; cu.size = co; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    if FONT:
        cu.font = FONT
    o = bpy.data.objects.new(ten, cu); o.data.materials.append(vl); o.location = loc
    sc.collection.objects.link(o)
    return o


# ---- Camera, ánh sáng, nền đen (cho hologram) ----
dich_nhin = bpy.data.objects.new('DichNhin', None); sc.collection.objects.link(dich_nhin)
cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera')); sc.collection.objects.link(cam)
cam.data.lens = 35; cam.data.clip_end = 200
tt = cam.constraints.new('TRACK_TO'); tt.target = dich_nhin; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
sc.camera = cam

tam_tran = np.array(w(500, 380))
CANH = [  # (khung, vị trí camera, điểm nhìn)
    (0, (5.5, -16.0, 15.0), (0.0, 0.5, 0.0)),
    (130, (3.0, -14.0, 12.5), (-0.3, 1.0, 0.0)),
    (F_TOI, (tam_tran[0] + 3.0, tam_tran[1] - 5.5, 4.6), (tam_tran[0], tam_tran[1], 0.0)),
    (F_RUT1, (tam_tran[0] + 2.2, tam_tran[1] - 3.0, 2.4), (tam_tran[0] + 0.2, tam_tran[1] - 0.2, 0.0)),
    (F_DANH + 60, (tam_tran[0] + 5.0, tam_tran[1] - 9.0, 8.0), (tam_tran[0] - 0.8, tam_tran[1] + 0.6, 0.0)),
    (F_BAT, (tam_tran[0] - 4.0, tam_tran[1] - 7.5, 6.5), (tam_tran[0], tam_tran[1], 0.0)),
    (KET, (tam_tran[0] - 7.5, tam_tran[1] - 2.0, 7.5), (tam_tran[0], tam_tran[1], 0.0)),
]
for fr, vt, nh in CANH:
    khung(cam, fr, loc=tuple(map(float, vt))); khung(dich_nhin, fr, loc=tuple(map(float, nh)))

sun = bpy.data.objects.new('MatTroi', bpy.data.lights.new('MatTroi', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3.2; sun.rotation_euler = (math.radians(50), 0, math.radians(35))
fill = bpy.data.objects.new('AnhSangPhu', bpy.data.lights.new('AnhSangPhu', 'AREA')); sc.collection.objects.link(fill)
fill.data.energy = 4000; fill.data.size = 30; fill.location = (0, 0, 20)
sc.world = bpy.data.worlds.new('Nen'); sc.world.use_nodes = True
nen = sc.world.node_tree.nodes['Background']
nen.inputs['Color'].default_value = (0, 0, 0, 1); nen.inputs['Strength'].default_value = 0.0


def khung_hang(o):
    """Đổi các khóa chuyển động của vật thể sang kiểu bật/tắt tức thì."""
    ad = o.animation_data
    if ad and ad.action:
        for fc in getattr(ad.action, 'fcurves', []):
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'


# ---- Phụ đề từng pha (gắn theo camera) – nội dung lấy từ bảng dữ kiện, CHỜ GV SỬ DUYỆT ----
PHU_DE = [
    (0, 135, 'TRẬN BẠCH ĐẰNG\nngày 8/3 năm Mậu Tý (9/4/1288)'),
    (140, 325, 'Nước triều lên: Nguyễn Khoái nhử\nthủy quân Nguyên vào trận địa cọc'),
    (330, 450, 'Triều rút: bãi cọc nhô lên,\nthuyền giặc mắc cọc, vỡ, đắm'),
    (455, 695, 'Quân Trần đánh ập từ mọi phía,\nthả bè lửa đốt thuyền giặc'),
    (700, KET + 1, 'Bắt hơn 400 chiến thuyền,\nbắt sống Ô Mã Nhi'),
]
for n, (a, b, s) in enumerate(PHU_DE):
    # phụ đề ở mép TRÊN khung hình: trên kim tự tháp mép trên là phần rộng nhất của mặt mica, không bị cắt
    o = chu(f'PhuDe_{n}', s, 0.06, VL['chu'], loc=(0, 0.36, -1.2))
    o.parent = cam
    khung(o, 0, scale=0.0)
    if a > 0:
        khung(o, a - 1, scale=0.0)
    khung(o, a, scale=1.0); khung(o, b - 1, scale=1.0); khung(o, b, scale=0.0)
    khung_hang(o)


# ---- Nhãn địa danh và cánh quân (luôn quay về phía camera) ----
def nhan(ten, s, px, py, cao, vl, f_hien, f_an=None, co=0.20):
    x, y = w(px, py)
    o = chu(ten, s, co, vl, loc=(x, y, max(cao_tai(x, y), NUOC_LEN) + cao))
    c = o.constraints.new('TRACK_TO'); c.target = cam; c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'
    hien(o, f_hien, f_an)
    return o


for s, px, py in [('Sông Bạch Đằng', 445, 560), ('Sông Chanh', 680, 400), ('Sông Rút', 560, 640), ('Sông Giá', 240, 215),
                  ('Sông Đá Bạc', 520, 60), ('Núi Tràng Kênh', 330, 165), ('Đảo Hà Nam', 680, 560), ('Yên Giang', 600, 300)]:
    nhan('DiaDanh_' + s, s, px, py, 0.35, VL['chu_xanh'], 10, 300, co=0.28)
for m in BAI_COC:
    nhan('NhanBai_' + m['ten'], m['ten'].replace('Bãi cọc ', 'Bãi cọc\n'), m['x'] + 40, m['y'] - 10, 0.25, VL['chu'],
         F_RUT0 + 20, F_DANH + 10, co=0.16)
for n, (ten, _, s, (px, py)) in enumerate(MUI_VIET):
    nhan('NhanMui_' + ten, s, px, py, 0.55, VL['chu_do'], F_DANH + n * 14, F_BAT + 120, co=0.24)

# Ánh lửa (đèn điểm) theo các thuyền cháy
for i, (o, *_r) in enumerate(thuyen_ng):
    if i % 3 == 0:
        l = bpy.data.objects.new(f'AnhLua_{i}', bpy.data.lights.new(f'AnhLua_{i}', 'POINT'))
        l.data.color = (1, 0.5, 0.15); l.data.shadow_soft_size = 0.05
        sc.collection.objects.link(l); l.parent = o; l.location = (0, 0, 0.12)
        l.data.energy = 0; l.data.keyframe_insert('energy', frame=F_LUA + 20)
        l.data.energy = 25; l.data.keyframe_insert('energy', frame=F_LUA + 80)

# ---- Render EEVEE, khung vuông 720×720 cho hologram ----
sc.render.engine = 'BLENDER_EEVEE'
sc.eevee.taa_render_samples = 32
sc.view_settings.view_transform = 'Standard'           # giữ màu đỏ, xanh của mũi tên không bị bạc
sc.render.resolution_x = sc.render.resolution_y = 720

if CHE_DO == 'anh':
    cac_khung = [int(v) for v in THEM.split(',')] if THEM else [60, 250, 440, 560, 760]
    for fr in cac_khung:
        sc.frame_set(fr)
        sc.render.filepath = os.path.join(RA, f'sa-ban-{fr:03d}.png')
        bpy.ops.render.render(write_still=True)
    print('[sa_ban] đã chụp', cac_khung)
else:
    sc.render.image_settings.media_type = 'VIDEO'
    sc.render.image_settings.file_format = 'FFMPEG'
    sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'
    sc.render.ffmpeg.constant_rate_factor = 'HIGH'; sc.render.ffmpeg.gopsize = 24
    sc.render.filepath = RA
    if THEM:
        bpy.ops.wm.save_as_mainfile(filepath=THEM)
    bpy.ops.render.render(animation=True)
    print('[sa_ban] đã render video', RA)
