# lan_muong_phang.py – Lán làm việc của Đại tướng Võ Nguyên Giáp tại Sở Chỉ huy chiến dịch Điện Biên Phủ (Mường Phăng)
#
# Chạy:  blender -b -P tools/blender/lan_muong_phang.py -- <ra.glb> [anh_xem_truoc.png]
#
# Căn cứ (xem docs/tai-nguyen/lan-muong-phang-su-lieu.md – CHỜ GV LỊCH SỬ DUYỆT):
#   - Lán khoảng 18–20 m², 2 gian (làm việc / nghỉ), mái tranh, vách liếp nứa ốp cỏ gianh bên ngoài (Nhân Dân, VietnamPlus 2017).
#   - Lán nằm cao hơn đường mòn khoảng 2 m, có lối bậc lên; cạnh lán là hầm xuyên núi dài ~69–70 m, cửa hầm cao 1,7 m;
#     trước cửa có cây bưởi, phía trước có suối nhỏ, xung quanh rừng già (Nhân Dân, Báo Lào Cai 2024).
#   - Hình dáng, kích thước từng phần ước lượng theo ảnh chụp di tích hiện nay (không có bản vẽ đo đạc).
# Vật liệu ảnh thật CC0 (Poly Haven): forest_leaves_02, mossy_rock, bamboo_wall, bark_brown_02, clay_plaster; tranh vẽ thủ tục.
# Mô hình tự dựng bằng code; nướng về 1 bộ ảnh 2048 cho Pi.

import math
import os
import sys

import bmesh
import bpy
import mathutils
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vat_lieu_that as vlt                                            # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
RA = argv[0] if argv else 'lan-muong-phang.glb'
ANH = argv[1] if len(argv) > 1 else None

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
rng = np.random.default_rng(1954)

# ---- Kích thước (mét) ----
NEN = 1.4              # nền lán cao hơn lối đi phía trước
DAI, SAU = 6.0, 3.0    # lán 6 × 3 m = 18 m²
CAO_VACH = 1.75
CAO_NOC = 3.25
DUA = 0.55             # mái đua


def luoi(ten, d, f, vls, min_=False):
    me = bpy.data.meshes.new(ten)
    me.from_pydata([tuple(map(float, v)) for v in d], [], [m for m, _ in f])
    for v in vls:
        me.materials.append(v)
    me.polygons.foreach_set('material_index', [i for _, i in f])
    if min_:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.update()
    o = bpy.data.objects.new(ten, me); sc.collection.objects.link(o)
    return o


def hop(x0, x1, y0, y1, z0, z1, d, f, mi=0):
    b = len(d)
    d += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    for q in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        f.append((tuple(b + i for i in q), mi))


def tru(cx, cy, z0, z1, r0, r1, canh, d, f, mi=0, lech=(0.0, 0.0)):
    b = len(d)
    for z, r, t in ((z0, r0, 0.0), (z1, r1, 1.0)):
        for k in range(canh):
            a = 2 * math.pi * k / canh
            d.append((cx + lech[0] * t + r * math.cos(a), cy + lech[1] * t + r * math.sin(a), z))
    for k in range(canh):
        f.append(((b + k, b + (k + 1) % canh, b + canh + (k + 1) % canh, b + canh + k), mi))
    f.append((tuple(b + canh + k for k in range(canh)), mi))


# =====================================================================
# 1. VẬT LIỆU
# =====================================================================
def vl_tranh(ten, mau, do_loi=1.0):
    """Tranh (cỏ gianh) khô: các sợi chạy theo chiều dốc mái / chiều đứng của vách, màu nâu xám cũ, lồi lõm mạnh."""
    m = bpy.data.materials.new(ten); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    def song(huong):
        w = n.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = huong
        w.inputs['Scale'].default_value = 11.0; w.inputs['Distortion'].default_value = 3.5
        w.inputs['Detail'].default_value = 6.0; w.inputs['Detail Scale'].default_value = 2.5
        l.new(tc.outputs['Object'], w.inputs['Vector']); return w.outputs['Fac']
    hh = n.new('ShaderNodeNewGeometry'); xyz = n.new('ShaderNodeSeparateXYZ'); l.new(hh.outputs['Normal'], xyz.inputs['Vector'])
    ax = n.new('ShaderNodeMath'); ax.operation = 'ABSOLUTE'; l.new(xyz.outputs['X'], ax.inputs[0])
    ay = n.new('ShaderNodeMath'); ay.operation = 'ABSOLUTE'; l.new(xyz.outputs['Y'], ay.inputs[0])
    chon = n.new('ShaderNodeMath'); chon.operation = 'GREATER_THAN'; l.new(ax.outputs[0], chon.inputs[0]); l.new(ay.outputs[0], chon.inputs[1])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'FLOAT'
    l.new(chon.outputs[0], mx.inputs[0]); l.new(song('X'), mx.inputs[2]); l.new(song('Y'), mx.inputs[3])
    soi = mx.outputs[0]
    nh = n.new('ShaderNodeTexNoise'); nh.inputs['Scale'].default_value = 1.2; nh.inputs['Detail'].default_value = 4
    l.new(tc.outputs['Object'], nh.inputs['Vector'])
    ram = n.new('ShaderNodeValToRGB')
    ram.color_ramp.elements[0].color = (mau[0] * 0.45, mau[1] * 0.45, mau[2] * 0.45, 1)
    ram.color_ramp.elements[1].color = (*mau, 1)
    tr = n.new('ShaderNodeMath'); tr.operation = 'MULTIPLY_ADD'; l.new(soi, tr.inputs[0]); tr.inputs[1].default_value = 1.1
    l.new(nh.outputs['Fac'], tr.inputs[2])
    tr2 = n.new('ShaderNodeMath'); tr2.operation = 'SUBTRACT'; l.new(tr.outputs[0], tr2.inputs[0]); tr2.inputs[1].default_value = 0.35
    l.new(tr2.outputs[0], ram.inputs['Fac'])
    l.new(ram.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.95
    bu = n.new('ShaderNodeBump'); bu.inputs['Distance'].default_value = 0.03; bu.inputs['Strength'].default_value = do_loi
    l.new(soi, bu.inputs['Height']); l.new(bu.outputs['Normal'], b.inputs['Normal'])
    return m


def vl_la_cay():
    """Tán lá rừng: cụm lá (Voronoi 3D), màu xanh đậm nhạt xen kẽ."""
    m = bpy.data.materials.new('TanLa'); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    ma = n.new('ShaderNodeMapping'); ma.inputs['Scale'].default_value = (7, 7, 7); l.new(tc.outputs['Object'], ma.inputs['Vector'])
    v = n.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 1.0; l.new(ma.outputs['Vector'], v.inputs['Vector'])
    sep = n.new('ShaderNodeSeparateColor'); l.new(v.outputs['Color'], sep.inputs['Color'])
    ram = n.new('ShaderNodeValToRGB')
    ram.color_ramp.elements[0].color = (0.03, 0.07, 0.02, 1); ram.color_ramp.elements[1].color = (0.16, 0.26, 0.07, 1)
    l.new(sep.outputs[0], ram.inputs['Fac'])
    vom = n.new('ShaderNodeMapRange'); vom.clamp = True; vom.inputs['From Min'].default_value = 0.65; vom.inputs['From Max'].default_value = 0.0
    l.new(v.outputs['Distance'], vom.inputs['Value'])
    nhan = n.new('ShaderNodeMix'); nhan.data_type = 'RGBA'; nhan.blend_type = 'MULTIPLY'; nhan.inputs[0].default_value = 1.0
    l.new(ram.outputs['Color'], nhan.inputs[6])
    bo = n.new('ShaderNodeMath'); bo.operation = 'MULTIPLY_ADD'; l.new(vom.outputs['Result'], bo.inputs[0]); bo.inputs[1].default_value = 0.6; bo.inputs[2].default_value = 0.4
    cm = n.new('ShaderNodeCombineColor')
    for i in range(3):
        l.new(bo.outputs[0], cm.inputs[i])
    l.new(cm.outputs['Color'], nhan.inputs[7])
    l.new(nhan.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.8
    bu = n.new('ShaderNodeBump'); bu.inputs['Distance'].default_value = 0.05
    l.new(vom.outputs['Result'], bu.inputs['Height']); l.new(bu.outputs['Normal'], b.inputs['Normal'])
    return m


VL_DAT = vlt.vat_lieu_pbr('NenLaRung', 'forest_leaves_02', co_m=1.1, bao_hoa=0.8, sang=0.8, toa_do='vat_the')
VL_DA = vlt.vat_lieu_pbr('DaReu', 'mossy_rock', co_m=1.8, bao_hoa=0.8, sang=0.95, toa_do='vat_the')
VL_BAC = vlt.vat_lieu_pbr('BacXiMang', 'clay_plaster', co_m=1.2, bao_hoa=0.12, sang=1.25, toa_do='vat_the')
VL_REU = vlt.vat_lieu_pbr('BacReu', 'mossy_rock', co_m=0.9, bao_hoa=0.6, sang=1.0, toa_do='vat_the')
VL_MAI = vl_tranh('MaiTranh', (0.50, 0.42, 0.29), 1.0)
VL_VACH = vl_tranh('VachCoGianh', (0.62, 0.52, 0.34), 0.7)
VL_NUA = vlt.vat_lieu_pbr('LiepNua', 'bamboo_wall', co_m=1.0, bao_hoa=0.9, sang=1.0, toa_do='vat_the')
VL_TRE = vlt.vat_lieu_go('CotTre', (0.36, 0.30, 0.18), toa_do='vat_the', co_van=30, nham=0.7)
VL_TOI = vlt.vat_lieu_mau('TrongToi', (0.015, 0.012, 0.01), nham=1.0)
VL_VO = vlt.vat_lieu_pbr('VoCay', 'bark_brown_02', co_m=0.8, bao_hoa=0.8, sang=0.95, toa_do='vat_the')
VL_LA = vl_la_cay()

# =====================================================================
# 2. ĐỊA HÌNH: lối đi thấp phía trước, sườn đồi sau lán cao dần, nền lán phẳng
# =====================================================================
X0, X1, Y0, Y1 = -6.0, 6.0, -5.0, 5.0
NXg, NYg = 48, 40


def cao_dat(x, y):
    nen_lan = NEN if y > -1.6 else NEN * max(0.0, min(1.0, (y + 3.6) / 2.0)) ** 1.2   # dốc từ lối đi lên nền lán
    doi = 0.0 if y < 1.8 else (y - 1.8) * 0.55                                       # sườn đồi sau lán
    nhieu = 0.06 * math.sin(1.3 * x + 0.7 * y) + 0.04 * math.sin(2.7 * x - 1.9 * y)
    return nen_lan + doi + nhieu * (0.3 if abs(x) < 3.6 and -1.8 < y < 1.9 else 1.0)


d, f = [], []
for j in range(NYg + 1):
    for i in range(NXg + 1):
        x = X0 + (X1 - X0) * i / NXg; y = Y0 + (Y1 - Y0) * j / NYg
        d.append((x, y, cao_dat(x, y)))
for j in range(NYg):
    for i in range(NXg):
        a = j * (NXg + 1) + i
        f.append(((a, a + 1, a + NXg + 2, a + NXg + 1), 0))
# vách đất quanh mép khối sa bàn (đáy z = -0.4)
vien = [(i, 0) for i in range(NXg)] + [(NXg, j) for j in range(NYg)] + [(i, NYg) for i in range(NXg, 0, -1)] + [(0, j) for j in range(NYg, 0, -1)]
b0 = len(d)
for i, j in vien:
    x, y, z = d[j * (NXg + 1) + i]
    d.append((x, y, -0.4))
for k, (i, j) in enumerate(vien):
    i2, j2 = vien[(k + 1) % len(vien)]
    a, c = j * (NXg + 1) + i, j2 * (NXg + 1) + i2
    f.append(((a, b0 + k, b0 + (k + 1) % len(vien), c), 0))
f.append((tuple(range(b0 + len(vien) - 1, b0 - 1, -1)), 0))
dat = luoi('Dat', d, f, [VL_DAT], min_=True)

# =====================================================================
# 3. BẬC ĐÁ LÊN NỀN LÁN + SÂN NHỎ TRƯỚC CỬA
# =====================================================================
d, f = [], []
SO_BAC = 8
for k in range(SO_BAC):
    y0 = -3.9 + k * 0.28; z1 = 0.05 + (k + 1) * (NEN / SO_BAC)
    hop(-0.75, 0.75, y0, y0 + 0.30, -0.3, z1, d, f, 0)
hop(-0.95, -0.75, -3.9, -1.6, -0.3, NEN * 0.6, d, f, 1)        # gờ rêu hai bên bậc
hop(0.75, 0.95, -3.9, -1.6, -0.3, NEN * 0.6, d, f, 1)
hop(-3.4, 3.4, -2.2, -1.55, NEN - 0.3, NEN + 0.04, d, f, 0)    # sân láng trước cửa lán
bac = luoi('BacDa', d, f, [VL_BAC, VL_REU])

# =====================================================================
# 4. LÁN: khung tre, vách cỏ gianh, cửa giữa + 2 cửa sổ, mái tranh 4 mái
# =====================================================================
d, f = [], []
xA, xB, yA, yB = -DAI / 2, DAI / 2, -SAU / 2, SAU / 2
z0 = NEN
T = 0.06
# vách (4 mặt) chừa lỗ cửa: chia thành các tấm
CUA = (-0.42, 0.42, 1.65)                 # cửa giữa mặt trước
SO = [(-2.15, -1.35, 0.85, 1.35), (1.35, 2.15, 0.85, 1.35)]   # 2 cửa sổ
# mặt trước: các đoạn ngang quanh cửa và cửa sổ
xs = [xA, SO[0][0], SO[0][1], CUA[0], CUA[1], SO[1][0], SO[1][1], xB]
for k in range(len(xs) - 1):
    a, c = xs[k], xs[k + 1]
    if k in (1, 5):                                            # cột cửa sổ: dưới + trên
        hop(a, c, yA - T, yA, z0, z0 + SO[0][2], d, f, 1)
        hop(a, c, yA - T, yA, z0 + SO[0][3], z0 + CAO_VACH, d, f, 1)
        hop(a, c, yA - 0.01, yA + 0.02, z0 + SO[0][2], z0 + SO[0][3], d, f, 2)   # lòng cửa sổ tối
    elif k == 3:                                               # cửa đi
        hop(a, c, yA - T, yA, z0 + CUA[2], z0 + CAO_VACH, d, f, 1)
        hop(a, c, yA - 0.01, yA + 0.02, z0, z0 + CUA[2], d, f, 2)
    else:
        hop(a, c, yA - T, yA, z0, z0 + CAO_VACH, d, f, 1)
hop(xA, xB, yB, yB + T, z0, z0 + CAO_VACH, d, f, 1)           # mặt sau
hop(xA - T, xA, yA - T, yB + T, z0, z0 + CAO_VACH, d, f, 1)    # 2 đầu hồi
hop(xB, xB + T, yA - T, yB + T, z0, z0 + CAO_VACH, d, f, 1)
hop(xA + 0.05, xB - 0.05, yA + 0.05, yB - 0.05, z0 + 1.0, z0 + CAO_VACH - 0.02, d, f, 5)   # vách nứa trong (thấy qua cửa)
# liếp cửa nứa chống lên (che mưa) phía trên cửa đi – như ảnh "từ liếp cửa nhìn ra"
b = len(d)
d += [(CUA[0] - 0.15, yA - T, z0 + CUA[2] + 0.05), (CUA[1] + 0.15, yA - T, z0 + CUA[2] + 0.05),
      (CUA[1] + 0.15, yA - 0.75, z0 + CUA[2] - 0.15), (CUA[0] - 0.15, yA - 0.75, z0 + CUA[2] - 0.15)]
f.append(((b, b + 1, b + 2, b + 3), 5)); f.append(((b + 3, b + 2, b + 1, b), 5))
# cột tre ở góc + giữa, nẹp tre ngang ốp vách
for x in (xA, xB, CUA[0] - 0.05, CUA[1] + 0.05, -1.35 - 0.8, 2.15):
    for y in (yA - T - 0.03, yB + T + 0.03):
        tru(x, y, z0 - 0.1, z0 + CAO_VACH + 0.15, 0.05, 0.045, 8, d, f, 3)
for z in (0.35, 1.05, CAO_VACH - 0.08):
    hop(xA - 0.1, xB + 0.1, yA - T - 0.05, yA - T, z0 + z - 0.025, z0 + z + 0.025, d, f, 3)
    hop(xA - 0.1, xB + 0.1, yB + T, yB + T + 0.05, z0 + z - 0.025, z0 + z + 0.025, d, f, 3)
# mái tranh 4 mái (dày 0,18 m), có độ võng nhẹ
eA, eB, fA, fB = xA - DUA, xB + DUA, yA - DUA, yB + DUA
zm = z0 + CAO_VACH - 0.05
RID = (DAI - SAU) / 2 + 0.1
for day, mi in ((0.0, 0), (-0.18, 0)):
    b = len(d)
    d += [(eA, fA, zm + day), (eB, fA, zm + day), (eB, fB, zm + day), (eA, fB, zm + day),
          (-RID, 0, z0 + CAO_NOC + day), (RID, 0, z0 + CAO_NOC + day)]
    if day == 0.0:
        f += [((b + 0, b + 1, b + 5, b + 4), 0), ((b + 2, b + 3, b + 4, b + 5), 0), ((b + 1, b + 2, b + 5), 0), ((b + 3, b + 0, b + 4), 0)]
    else:
        f += [((b + 4, b + 5, b + 1, b + 0), 0), ((b + 5, b + 4, b + 3, b + 2), 0), ((b + 5, b + 2, b + 1), 0), ((b + 4, b + 0, b + 3), 0)]
# viền dày mép mái
bt, bd_ = len(d) - 12, len(d) - 6
for k in range(4):
    a, c = bt + k, bt + (k + 1) % 4
    f.append(((a, bd_ + k, bd_ + (k + 1) % 4, c), 0))
# bó nóc
hop(-RID - 0.15, RID + 0.15, -0.14, 0.14, z0 + CAO_NOC - 0.06, z0 + CAO_NOC + 0.1, d, f, 0)
lan = luoi('Lan', d, f, [VL_MAI, VL_VACH, VL_TOI, VL_TRE, VL_TOI, VL_NUA])

# chia nhỏ mái để thêm gợn võng (giống tranh lợp dày)
bm = bmesh.new(); bm.from_mesh(lan.data)
mai = [fa for fa in bm.faces if fa.material_index == 0 and fa.calc_area() > 1.0]
bmesh.ops.subdivide_edges(bm, edges=list({e for fa in mai for e in fa.edges}), cuts=6, use_grid_fill=True)
for v in bm.verts:
    if v.co.z > z0 + CAO_VACH - 0.3 and any(fa.material_index == 0 for fa in v.link_faces):
        v.co.z += 0.025 * math.sin(3.1 * v.co.x) * math.sin(4.3 * v.co.y) - 0.03 * (1 - abs(v.co.x) / (DAI / 2 + DUA))
bm.to_mesh(lan.data); bm.free()

# =====================================================================
# 5. TẢNG ĐÁ LỚN BÊN TRÁI + CỬA HẦM XUYÊN NÚI (cao 1,7 m)
# =====================================================================
def tang_da(ten, cx, cy, cz, rx, ry, rz, seed, sub=3):
    me = bpy.data.meshes.new(ten)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    r_ = np.random.default_rng(seed)
    huong = r_.normal(size=(6, 3))
    for v in bm.verts:
        p = np.array(v.co)
        k = 1 + sum(0.12 / (q + 1) * math.sin(3.0 * (q + 1) * float(p @ huong[q]) + q) for q in range(6))
        v.co = mathutils.Vector((cx + p[0] * rx * k, cy + p[1] * ry * k, cz + max(p[2], -0.35) * rz * k))
    bm.to_mesh(me); bm.free()
    for pl in me.polygons:
        pl.use_smooth = True
    me.materials.append(VL_DA)
    o = bpy.data.objects.new(ten, me); sc.collection.objects.link(o)
    return o


da1 = tang_da('TangDa', -4.7, 0.3, NEN + 0.3, 1.9, 2.3, 2.6, 5)
da2 = tang_da('DaNho', -4.3, -2.3, NEN * 0.4, 0.7, 0.6, 0.55, 9, 2)
d, f = [], []
# cửa hầm: lối vào có tường và mái đá xây ăn sâu vào khối đá, lòng hầm tối (cao 1,7 m)
cx, yN, yT = -4.3, -1.75, -0.4           # giữa cửa, mép ngoài, lòng trong (đã nằm trong tảng đá)
RC, CC = 0.5, 1.7
hop(cx - RC - 0.22, cx - RC, yN, yT, NEN - 0.05, NEN + CC + 0.25, d, f, 1)          # tường trái
hop(cx + RC, cx + RC + 0.22, yN, yT, NEN - 0.05, NEN + CC + 0.25, d, f, 1)          # tường phải
hop(cx - RC - 0.22, cx + RC + 0.22, yN, yT, NEN + CC, NEN + CC + 0.25, d, f, 1)     # mái cửa
hop(cx - RC, cx + RC, yN, yT, NEN - 0.05, NEN + 0.01, d, f, 1)                     # nền
b = len(d)
d += [(cx - RC, yT, NEN), (cx + RC, yT, NEN), (cx + RC, yT, NEN + CC), (cx - RC, yT, NEN + CC)]
f.append(((b, b + 1, b + 2, b + 3), 0))                                             # lòng hầm tối
cua_ham = luoi('CuaHam', d, f, [VL_TOI, VL_DA])

# =====================================================================
# 6. CÂY RỪNG (thân vỏ thật + tán lá) và cây bưởi trước cửa
# =====================================================================
d, f = [], []
CAY = [(-1.8, 4.2, 7.5, 0.28), (2.6, 4.4, 8.5, 0.32), (5.2, 2.2, 6.5, 0.24), (4.9, -3.6, 5.5, 0.2), (-5.4, -3.9, 5.0, 0.2),
       (0.5, 4.6, 6.0, 0.2), (-4.2, 4.0, 6.8, 0.26), (2.4, -2.6, 2.6, 0.07)]      # cây cuối: cây bưởi nhỏ trước cửa
for (x, y, h, r) in CAY:
    z = cao_dat(x, y) - 0.2
    lech = rng.normal(0, 0.25, 2) * (h / 8)
    tru(x, y, z, z + h * 0.72, r, r * 0.55, 10, d, f, 0, lech=tuple(lech))
    # 2 cành chính
    for g in (rng.uniform(0, 6.3), rng.uniform(0, 6.3)):
        tru(x + lech[0] * 0.6, y + lech[1] * 0.6, z + h * 0.45, z + h * 0.8, r * 0.4, r * 0.2, 6, d, f, 0,
            lech=(math.cos(g) * h * 0.18, math.sin(g) * h * 0.18))
vo = luoi('ThanCay', d, f, [VL_VO], min_=True)

def anh_la(kt=512):
    """Vẽ ảnh chùm lá (RGBA): vài trăm lá hình bầu dục, gân giữa sẫm, màu xanh lệch nhau; nền trong suốt."""
    r_ = np.random.default_rng(7)
    rgba = np.zeros((kt, kt, 4), np.float32)
    Y, X = np.mgrid[0:kt, 0:kt] + 0.5
    for _ in range(520):
        cx_, cy_ = r_.uniform(20, kt - 20, 2)
        if math.hypot(cx_ - kt / 2, cy_ - kt / 2) > kt * 0.47:
            continue
        g = r_.uniform(0, math.pi); dai = r_.uniform(16, 30); rong = dai * r_.uniform(0.32, 0.45)
        u = (X - cx_) * math.cos(g) + (Y - cy_) * math.sin(g); v = -(X - cx_) * math.sin(g) + (Y - cy_) * math.cos(g)
        k = (u / dai) ** 2 + (v / rong) ** 2
        la_ = k < 1
        if not la_.any():
            continue
        mau = np.array([r_.uniform(0.05, 0.16), r_.uniform(0.13, 0.30), r_.uniform(0.03, 0.08)])
        bong = (0.75 + 0.35 * (1 - k)) * (1 - 0.35 * (np.abs(v) < 1.2))          # sáng giữa lá, gân giữa sẫm
        for c in range(3):
            rgba[..., c] = np.where(la_, mau[c] * bong, rgba[..., c])
        rgba[..., 3] = np.where(la_, 1.0, rgba[..., 3])
    img = bpy.data.images.new('chum_la', kt, kt, alpha=True)
    img.pixels.foreach_set(rgba[::-1].ravel()); img.pack()
    return img


def vl_tam_la(img):
    m = bpy.data.materials.new('TamLa'); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    t = n.new('ShaderNodeTexImage'); t.image = img
    l.new(t.outputs['Color'], b.inputs['Base Color'])
    cat = n.new('ShaderNodeMath'); cat.operation = 'GREATER_THAN'; cat.inputs[1].default_value = 0.5     # glTF: alphaMode MASK
    l.new(t.outputs['Alpha'], cat.inputs[0]); l.new(cat.outputs[0], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = 0.75
    m.use_backface_culling = False
    try:
        m.surface_render_method = 'DITHERED'
    except Exception:
        pass
    return m


VL_TAMLA = vl_tam_la(anh_la())
d, f, uvl, tam = [], [], [], []
for (x, y, h, r) in CAY:
    z = cao_dat(x, y)
    nho = h < 4
    c0 = np.array([x, y, z + h * (0.62 if nho else 0.86)])
    ban_kinh = np.array([1.0, 1.0, 0.75]) * (0.9 if nho else h * 0.36)
    for _ in range(40 if nho else 110):
        p_ = rng.normal(0, 1, 3); p_ = p_ / np.linalg.norm(p_) * rng.uniform(0.35, 1.0) ** 0.5
        c = c0 + p_ * ban_kinh
        co_ = rng.uniform(0.35, 0.6) if nho else rng.uniform(0.9, 1.6)
        q = mathutils.Quaternion(mathutils.Vector(rng.normal(0, 1, 3)).normalized(), rng.uniform(0, 6.3))
        b = len(d)
        for (u_, v_) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            d.append(tuple(c + np.array(q @ mathutils.Vector((u_ * co_ / 2, v_ * co_ / 2, 0)))))
            uvl.append(((u_ + 1) / 2, (v_ + 1) / 2)); tam.append(c0)
        f.append(((b, b + 1, b + 2, b + 3), 0))
me = bpy.data.meshes.new('TanLa'); me.from_pydata(d, [], [q for q, _ in f]); me.materials.append(VL_TAMLA)
lop = me.uv_layers.new(name='UVMap')
idx = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', idx)
lop.data.foreach_set('uv', np.asarray(uvl, np.float32)[idx].ravel())
# pháp tuyến hướng ra từ tâm tán: cả tán sáng tối mềm như một khối lá thật
nv = [tuple((np.array(d[i]) - tam[i]) / (np.linalg.norm(np.array(d[i]) - tam[i]) + 1e-6)) for i in idx]
me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
me.normals_split_custom_set(nv)
me.update()
la = bpy.data.objects.new('TanLa', me); sc.collection.objects.link(la)

# =====================================================================
# 7. GỘP, NƯỚNG ẢNH, XUẤT
# =====================================================================
bpy.ops.object.select_all(action='DESELECT')
cac = [dat, bac, lan, da1, da2, cua_ham, vo]
for o in cac:
    o.select_set(True)
bpy.context.view_layer.objects.active = lan
bpy.ops.object.join()
gop = bpy.context.view_layer.objects.active
gop.name = 'LanMuongPhang'
# vát nhẹ cạnh cho bắt sáng như vật thật
bv = gop.modifiers.new('Vat', 'BEVEL'); bv.width = 0.015; bv.segments = 1; bv.limit_method = 'ANGLE'
bpy.ops.object.modifier_apply(modifier='Vat')
tam_giac = sum(len(p.vertices) - 2 for p in gop.data.polygons)
print(f'[lan] {tam_giac} tam giác')
vlt.nuong_tai_cho(gop, 2048, mau_ao=32, ao_xa=1.2, ten='LanMuongPhang')
bpy.ops.object.select_all(action='DESELECT'); gop.select_set(True); la.select_set(True)
bpy.ops.export_scene.gltf(filepath=RA, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
                          export_image_format='JPEG', export_jpeg_quality=88)
print('[lan] đã xuất', RA)

if ANH:
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = 35
    cam.location = (3.5, -13.5, 6.0)
    cam.rotation_euler = (mathutils.Vector((-0.6, 0.5, 2.0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sc.collection.objects.link(sun)
    sun.data.energy = 3.5; sun.rotation_euler = (math.radians(45), math.radians(15), math.radians(30))
    w = bpy.data.worlds.get('TheGioi') or bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.62, 0.72, 1)
    sc.render.engine = 'BLENDER_EEVEE'
    sc.view_settings.view_transform = 'AgX'
    sc.render.resolution_x, sc.render.resolution_y = 1280, 860
    sc.render.filepath = ANH
    bpy.ops.render.render(write_still=True)
