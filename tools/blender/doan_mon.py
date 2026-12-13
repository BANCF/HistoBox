# doan_mon.py – Dựng mô hình MINH HỌA Đoan Môn, Hoàng thành Thăng Long (Hà Nội)
#
# Chạy (không cần mở giao diện Blender):
#   "F:/Blender/blender.exe" -b -P tools/blender/doan_mon.py -- <ra.glb> [anh_xem_truoc.png] [file.blend]
#
# Dựng theo nguồn và ảnh thật (xem docs/tai-nguyen/doan-mon-su-lieu.md):
#   - Đoan Môn có cấu trúc hình chữ U, từ Đông sang Tây dài 46,5 m; có 5 vòm cổng, vòm chính giữa dành cho vua
#     (Báo Nhân Dân, "Di tích Đoan Môn"; Wikipedia tiếng Việt);
#   - cổng hiện còn do nhà Lê sơ xây (thế kỷ 15), tu bổ thời Nguyễn (thế kỷ 19); khảo cổ cho thấy Đoan Môn thời Lý, Trần, Lê
#     về cơ bản ở cùng một vị trí, dưới nền có đường lát gạch hoa chanh thời Trần (Nhân Dân);
#   - trên nóc là lầu kiểu hai tầng tám mái;
#   - ảnh Wikimedia Commons (Phan Minh Tuấn, CC BY-SA 4.0, 2015): tường gạch vồ xám nâu, lầu tường vàng, mái ngói nâu đỏ.
# LƯU Ý LỊCH SỬ: đây là dáng Đoan Môn HIỆN NAY (thời Lê – Nguyễn), KHÔNG phải cổng thời Trần.
# Chiều cao, chiều sâu, kích thước cửa và lầu là ƯỚC LƯỢNG theo tỉ lệ ảnh. GV Lịch sử cần xem lại.

import sys
import math
import bpy
import bmesh
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT_GLB = argv[0] if argv else 'doan-mon.glb'
OUT_PNG = argv[1] if len(argv) > 1 else ''
OUT_BLEND = argv[2] if len(argv) > 2 else ''

# ---------------- Kích thước (mét); trục x: Đông → Tây ngược lại, y: Nam (-) → Bắc (+) ----------------
DAI = 46.5                   # chiều dài Đông – Tây (nguồn)
CAO = 6.5                    # chiều cao tường thành (ước lượng theo ảnh)
NUA_GIUA = 13.0              # nửa bề ngang khối giữa (chứa 3 cửa giữa)
NUA_THAN = 19.0              # nửa bề ngang phần tường cao (tới hết 2 cửa ngoài); ngoài nữa là tường dốc xuống
SAU_GIUA = 9.0               # chiều sâu khối giữa
SAU_CANH = 22.0              # chiều sâu 2 cánh chữ U (kéo về phía Bắc)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rng = np.random.default_rng(1010)


# ---------------- Ảnh bề mặt tự vẽ bằng code ----------------
def tao_anh(ten, rong, cao, ham_mau):
    y, x = np.mgrid[0:cao, 0:rong].astype(np.float32)
    r, g, b = ham_mau(x, y)
    img = bpy.data.images.new(ten, rong, cao, alpha=False)
    img.pixels.foreach_set(np.clip(np.stack([r, g, b, np.ones_like(r)], -1), 0, 1).astype(np.float32).ravel())
    img.pack()
    return img


NHIEU = rng.random((512, 512)).astype(np.float32)
VET = np.repeat(rng.random((1, 512)).astype(np.float32), 512, axis=0)
VET = np.clip((VET - 0.5) * 2.0, 0, 1) * np.linspace(0.3, 1.0, 512, dtype=np.float32)[:, None]   # ố đậm dần xuống chân


def mau_gach_vo(x, y):
    """Gạch vồ cỡ lớn (ô ảnh 512 px = 2 m): 5 viên mỗi hàng, 12 hàng, xám nâu loang ố."""
    hang = np.floor(y / (512 / 12)); lech = (hang % 2) * (512 / 10)
    vx = ((x + lech) % (512 / 5)) / (512 / 5); vy = (y % (512 / 12)) / (512 / 12)
    vua = (vx < 0.025) | (vy < 0.07)
    sac = (np.sin(hang * 12.9898 + np.floor((x + lech) / (512 / 5)) * 78.233) * 43758.5453) % 1.0
    xi, yi = x.astype(int) % 512, y.astype(int) % 512
    k = 0.88 + 0.2 * sac + 0.1 * (NHIEU[yi, xi] - 0.5) - 0.3 * VET[yi, xi]
    r, g, b = 0.50 * k, 0.46 * k, 0.40 * k
    m = 0.52 - 0.12 * VET[yi, xi]
    return np.where(vua, m, r), np.where(vua, m * 0.97, g), np.where(vua, m * 0.9, b)


def mau_tuong_vang(x, y):
    """Tường trát vôi vàng của lầu, hơi loang."""
    xi, yi = x.astype(int) % 512, y.astype(int) % 512
    k = 1.0 + 0.06 * (NHIEU[yi, xi] - 0.5) - 0.12 * VET[yi, xi]
    return 0.86 * k, 0.66 * k, 0.30 * k


def mau_ngoi(x, y):
    """Mái ngói ống: sọc dọc theo hàng ngói, nâu đỏ."""
    u = (x % 64) / 64
    v = (y % 32) / 32
    xi, yi = x.astype(int) % 512, y.astype(int) % 512
    k = 0.75 + 0.35 * np.sin(u * math.pi) - 0.12 * (v < 0.08) + 0.08 * (NHIEU[yi, xi] - 0.5)
    return 0.46 * k, 0.21 * k, 0.12 * k


def vat_lieu(ten, anh=None, mau=(1, 1, 1), nham=0.85):
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Roughness'].default_value = nham
    if anh:
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = anh
        m.node_tree.links.new(t.outputs['Color'], bsdf.inputs['Base Color'])
    else:
        bsdf.inputs['Base Color'].default_value = (*mau, 1)
    return m


# Vật liệu ẢNH THẬT (Poly Haven, CC0), chỉnh màu theo ảnh Đoan Môn trên Wikimedia Commons
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vat_lieu_that as vlt
VL_GACH = vlt.vat_lieu_pbr('GachVo', 'castle_brick_01', co_m=2.4, bao_hoa=0.55, sang=0.95)          # gạch vồ xám nâu, rêu
VL_DA = vlt.vat_lieu_pbr('DaChanTuong', 'castle_wall_varriation', co_m=3.5, bao_hoa=0.3, sang=1.05)
VL_VANG = vlt.vat_lieu_pbr('TuongVang', 'clay_plaster', co_m=3.0, bao_hoa=0.15, sang=2.2, nhuom=(1.0, 0.72, 0.28))
VL_NGOI = vlt.vat_lieu_pbr('NgoiNauDo', 'clay_roof_tiles_02', co_m=1.6, bao_hoa=0.55, sang=0.62, do_loi=1.5)
VL_CUA = vlt.vat_lieu_go('CuaGoSam', (0.11, 0.055, 0.03))
VL_TOI = vlt.vat_lieu_mau('LongCua', (0.012, 0.010, 0.008), nham=1.0)
VL_BIEN = vlt.vat_lieu_pbr('BienDa', 'clay_plaster', co_m=1.5, bao_hoa=0.05, sang=1.8)
VL_CO = vlt.vat_lieu_pbr('Co', 'grass_ground', co_m=4.0, bao_hoa=2.0, sang=1.0, nhuom=(0.62, 1.0, 0.45))
VL_SAN = vlt.vat_lieu_pbr('SanLatGach', 'brick_pavement', co_m=2.0, bao_hoa=0.25, sang=1.3)
VL_GO = vlt.vat_lieu_go('CotGo', (0.42, 0.13, 0.07))

cac_phan = []


def luoi(ten, ham, vl):
    bm = bmesh.new(); ham(bm)
    me = bpy.data.meshes.new(ten); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(ten, me); scene.collection.objects.link(o)
    o.data.materials.append(vl); cac_phan.append(o)
    return o


def hop(ten, x0, x1, y0, y1, z0, z1, vl):
    def ham(bm):
        vs = [bm.verts.new(v) for v in [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                                        (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]]
        for f in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            bm.faces.new([vs[i] for i in f])
    return luoi(ten, ham, vl)


def nem(ten, diem, vl):
    """Khối lăng trụ đứng từ đa giác đáy (x, y, z0, z1 cho từng đỉnh: dùng cho tường dốc)."""
    def ham(bm):
        n = len(diem)
        duoi = [bm.verts.new((x, y, z0)) for x, y, z0, z1 in diem]
        tren = [bm.verts.new((x, y, z1)) for x, y, z0, z1 in diem]
        bm.faces.new(duoi[::-1]); bm.faces.new(tren)
        for i in range(n):
            bm.faces.new([duoi[i], duoi[(i + 1) % n], tren[(i + 1) % n], tren[i]])
    return luoi(ten, ham, vl)


def vom(ten, cx, y, rong, cao, z0, huong, vl, nho=0.0):
    """Tấm hình cửa vòm đặt trên mặt tường (huong = -1 mặt Nam, +1 mặt Bắc); nho: lệch ra khỏi tường."""
    def ham(bm):
        r = rong / 2; ct = cao - r
        bien = [(-r, 0), (r, 0), (r, ct)] + [(r * math.cos(a), ct + r * math.sin(a)) for a in np.linspace(0, math.pi, 11)[1:-1]] + [(-r, ct)]
        vs = [bm.verts.new((cx + u, y + huong * nho, z0 + v)) for u, v in bien]
        bm.faces.new(vs if huong < 0 else vs[::-1])
    return luoi(ten, ham, vl)


def cua_vom(ten, cx, rong, cao, y_nam, y_bac):
    """Một cửa vòm xuyên tường: viền đá, cánh cửa gỗ sẫm ở mặt Nam, lòng tối ở mặt Bắc."""
    vom(f'{ten}_VienNam', cx, y_nam, rong + 0.7, cao + 0.35, 0, -1, VL_DA, 0.02)
    vom(f'{ten}_CuaNam', cx, y_nam, rong, cao, 0, -1, VL_CUA, 0.04)
    vom(f'{ten}_VienBac', cx, y_bac, rong + 0.7, cao + 0.35, 0, 1, VL_DA, 0.02)
    vom(f'{ten}_LongBac', cx, y_bac, rong, cao, 0, 1, VL_TOI, 0.04)


def mai_dao(ten, cx, cy, rx, ry, z_dien, z_noc, noc, cong, vl):
    """Mái bốn mặt (mái chảy hai đầu hồi), đầu đao 4 góc cong vếch lên 'cong' mét."""
    def ham(bm):
        g = [bm.verts.new((cx + sx * rx, cy + sy * ry, z_dien + cong)) for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
        gi = [bm.verts.new((cx + sx * rx * 0.55, cy + sy * ry, z_dien)) for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
        gb = [bm.verts.new((cx + sx * rx, cy + sy * ry * 0.4, z_dien + cong * 0.2)) for sx, sy in [(1, -1), (1, 1), (-1, 1), (-1, -1)]]
        n0, n1 = bm.verts.new((cx - noc, cy, z_noc)), bm.verts.new((cx + noc, cy, z_noc))
        f = bm.faces.new
        f([g[0], gi[0], n0]); f([gi[0], gi[1], n1, n0]); f([gi[1], g[1], n1])               # mặt trước
        f([g[2], gi[2], n1]); f([gi[2], gi[3], n0, n1]); f([gi[3], g[3], n0])               # mặt sau
        f([g[1], gb[0], n1]); f([gb[0], gb[1], n1]); f([gb[1], g[2], n1])                   # hồi phải
        f([g[3], gb[2], n0]); f([gb[2], gb[3], n0]); f([gb[3], g[0], n0])                   # hồi trái
        f([g[0], gi[0], gi[1], g[1], gb[0], gb[1], g[2], gi[2], gi[3], g[3], gb[2], gb[3]][::-1])  # mặt dưới
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    luoi(ten, ham, vl)
    hop(f'{ten}_BoNoc', cx - noc - 0.2, cx + noc + 0.2, cy - 0.18, cy + 0.18, z_noc - 0.05, z_noc + 0.3, VL_NGOI)
    for s in (-1, 1):                                                       # hai đầu kìm trên bờ nóc
        hop(f'{ten}_Kim{s}', cx + s * (noc + 0.2) - 0.18, cx + s * (noc + 0.2) + 0.18, cy - 0.15, cy + 0.15, z_noc + 0.3, z_noc + 0.85, VL_NGOI)


# ---------------- Nền: bãi cỏ phía Nam, sân lát, lối đi giữa ----------------
hop('BaiCo', -26, 26, -15, 25, -0.3, 0.0, VL_CO)
hop('SanTruoc', -25, 25, -12, -6.0, 0.0, 0.03, VL_SAN)
hop('LoiDiGiua', -3, 3, -15, -12, 0.0, 0.03, VL_SAN)

# ---------------- Thân thành hình chữ U (gạch vồ) ----------------
Y_NAM = -SAU_GIUA / 2
hop('KhoiGiua', -NUA_THAN, NUA_THAN, Y_NAM, Y_NAM + SAU_GIUA, 0, CAO, VL_GACH)
for s in (-1, 1):
    x0, x1 = sorted((s * NUA_GIUA, s * NUA_THAN))
    hop(f'Canh{s}', x0, x1, Y_NAM + SAU_GIUA, Y_NAM + SAU_CANH, 0, CAO, VL_GACH)            # cánh chữ U
    # tường dốc hai đầu (đường lên mặt thành): cao CAO ở trong, thấp dần ra ngoài
    xa, xb = s * NUA_THAN, s * DAI / 2
    nem(f'TuongDoc{s}', [(xa, Y_NAM, 0, CAO), (xb, Y_NAM, 0, 1.6), (xb, Y_NAM + SAU_GIUA, 0, 1.6), (xa, Y_NAM + SAU_GIUA, 0, CAO)][::(1 if s > 0 else -1)], VL_GACH)
    hop(f'ChanDa{s}', min(xa, xb), max(xa, xb), Y_NAM - 0.05, Y_NAM + SAU_GIUA + 0.05, 0, 0.9, VL_DA)
hop('ChanDaGiua', -NUA_THAN, NUA_THAN, Y_NAM - 0.06, Y_NAM + SAU_GIUA + 0.06, 0, 1.0, VL_DA)
# gờ đỉnh tường và tường chắn mái (nữ tường) quanh mặt thành
hop('GoDinh', -NUA_THAN - 0.15, NUA_THAN + 0.15, Y_NAM - 0.15, Y_NAM + SAU_GIUA + 0.15, CAO - 0.3, CAO, VL_DA)
for ten, (x0, x1, y0, y1) in {'NuNam': (-NUA_THAN, NUA_THAN, Y_NAM, Y_NAM + 0.5),
                             'NuTay': (-NUA_THAN, -NUA_THAN + 0.5, Y_NAM, Y_NAM + SAU_CANH),
                             'NuDong': (NUA_THAN - 0.5, NUA_THAN, Y_NAM, Y_NAM + SAU_CANH)}.items():
    hop(ten, x0, x1, y0, y1, CAO, CAO + 0.9, VL_GACH)
# chậu cây trên nữ tường mặt Nam (ảnh: hàng chậu hoa đỏ)
for k in range(-8, 9):
    if abs(k) < 3:
        continue
    x = k * 2.1
    hop(f'Chau{k}', x - 0.25, x + 0.25, Y_NAM + 0.05, Y_NAM + 0.45, CAO + 0.9, CAO + 1.25, VL_DA)
    hop(f'Hoa{k}', x - 0.3, x + 0.3, Y_NAM + 0.0, Y_NAM + 0.5, CAO + 1.25, CAO + 1.55, vlt.vat_lieu_mau('HoaDo', (0.10, 0.22, 0.07), nham=0.9) if k == -8 else bpy.data.materials['HoaDo'])

# ---------------- 5 cửa vòm: 3 cửa giữa sát nhau (giữa to nhất), 2 cửa ngoài ----------------
Y_BAC = Y_NAM + SAU_GIUA
cua_vom('CuaGiua', 0.0, 3.4, 4.6, Y_NAM, Y_BAC)
for s in (-1, 1):
    cua_vom(f'CuaCanh{s}', s * 5.2, 2.8, 3.9, Y_NAM, Y_BAC)
    cua_vom(f'CuaNgoai{s}', s * 16.0, 2.8, 3.9, Y_NAM, Y_BAC)
hop('BienDaDoanMon', -1.1, 1.1, Y_NAM - 0.06, Y_NAM, 5.15, 5.85, VL_BIEN)          # biển đá trên cửa giữa
for x in (-7.8, -2.6, 2.6, 7.8):                                                 # trụ áp ngăn các cửa giữa
    hop(f'TruAp{x}', x - 0.45, x + 0.45, Y_NAM - 0.25, Y_NAM, 0, CAO - 0.3, VL_GACH)

# ---------------- Lầu hai tầng tám mái (tường vàng, mái ngói nâu đỏ) ----------------
z = CAO
YL = Y_NAM + 3.6                                                        # tâm lầu, lùi vào sau nữ tường
hop('NenLau', -6.2, 6.2, YL - 3.4, YL + 3.4, z, z + 0.45, VL_DA); z += 0.45
hop('TangDuoi', -5.2, 5.2, YL - 2.6, YL + 2.6, z, z + 3.1, VL_VANG)
for x in (-3.0, 0.0, 3.0):
    vom(f'LauVomNam{x}', x, YL - 2.6, 1.3 if x == 0 else 1.1, 2.1 if x == 0 else 1.8, z + 0.0, -1, VL_TOI, 0.02)
    vom(f'LauVomBac{x}', x, YL + 2.6, 1.1, 1.8, z + 0.0, 1, VL_TOI, 0.02)
for y_ in (-1.0, 1.0):
    for s in (-1, 1):                                                   # cửa vòm hai mặt hồi
        def ham(bm, y_=y_, s=s):
            r = 0.5; ct = 1.3
            bien = [(-r, 0), (r, 0), (r, ct)] + [(r * math.cos(a), ct + r * math.sin(a)) for a in np.linspace(0, math.pi, 9)[1:-1]] + [(-r, ct)]
            vs = [bm.verts.new((s * 5.22, YL + y_ * 1.3 + u, z + v)) for u, v in bien]
            bm.faces.new(vs if s > 0 else vs[::-1])
        luoi(f'LauVomHoi{y_}{s}', ham, VL_TOI)
z += 3.1
mai_dao('MaiDuoi', 0, YL, 7.0, 4.2, z - 0.1, z + 1.3, 3.2, 0.7, VL_NGOI)
hop('TangTren', -3.4, 3.4, YL - 1.9, YL + 1.9, z + 0.6, z + 3.0, VL_VANG)
vom('LauTrenNam', 0, YL - 1.9, 1.2, 1.7, z + 0.9, -1, VL_TOI, 0.02)
vom('LauTrenBac', 0, YL + 1.9, 1.2, 1.7, z + 0.9, 1, VL_TOI, 0.02)
for s in (-1, 1):
    for x in (-2.6, 2.6):
        hop(f'CotGo{s}{x}', x - 0.12, x + 0.12, YL + s * 1.93 - 0.12, YL + s * 1.93 + 0.12, z + 0.6, z + 3.0, VL_GO)
z += 3.0
mai_dao('MaiTren', 0, YL, 4.9, 3.1, z - 0.1, z + 1.7, 1.9, 0.6, VL_NGOI)
z += 2.55

# ---------------- Gộp, UV theo mét ----------------
bpy.ops.object.select_all(action='DESELECT')
for o in cac_phan:
    o.select_set(True)
bpy.context.view_layer.objects.active = cac_phan[0]
bpy.ops.object.join()
mo_hinh = bpy.context.active_object
mo_hinh.name = 'DoanMon'
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.cube_project(cube_size=1.0, scale_to_bounds=False, correct_aspect=False)
bpy.ops.object.mode_set(mode='OBJECT')
so_tg = sum(len(p.vertices) - 2 for p in mo_hinh.data.polygons)
print(f'[doan_mon] dài {DAI} m, lầu cao tới {z:.1f} m, {len(mo_hinh.data.polygons)} mặt, khoảng {so_tg} tam giác')

vat = mo_hinh.modifiers.new('VatCanh', 'BEVEL'); vat.width = 0.03; vat.segments = 1; vat.limit_method = 'ANGLE'
bpy.context.view_layer.objects.active = mo_hinh
bpy.ops.object.modifier_apply(modifier=vat.name)
print(f"[doan_mon] sau khi vát cạnh: khoảng {sum(len(p.vertices) - 2 for p in mo_hinh.data.polygons)} tam giác; đang nướng…")
vlt.nuong_va_xuat(mo_hinh, OUT_GLB, kich_thuoc=2048, mau_ao=32)
print('[doan_mon] đã xuất', OUT_GLB)

# ---------------- Ảnh xem trước, góc gần giống ảnh Commons (chính diện, hơi chếch) ----------------
if OUT_PNG:
    bpy.ops.object.camera_add(location=(-20, -62, 9))
    cam = bpy.context.active_object
    d = [0 - cam.location[0], 2 - cam.location[1], 6 - cam.location[2]]
    cam.rotation_euler = (math.atan2(math.hypot(d[0], d[1]), -d[2]), 0, math.atan2(d[1], d[0]) - math.pi / 2)
    cam.data.lens = 35
    scene.camera = cam
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(40), 0, math.radians(-30)))
    bpy.context.active_object.data.energy = 3.5
    scene.world = bpy.data.worlds.new('nen')
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.65, 0.78, 1)
    scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.8
    scene.render.engine = 'BLENDER_EEVEE'
    scene.view_settings.view_transform = 'Standard'
    scene.render.resolution_x, scene.render.resolution_y = 1100, 620
    scene.render.filepath = OUT_PNG
    bpy.ops.render.render(write_still=True)
    print('[doan_mon] đã chụp', OUT_PNG)

if OUT_BLEND:
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
