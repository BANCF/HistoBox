# thap_pho_minh.py – Dựng mô hình MINH HỌA Tháp Phổ Minh (chùa Phổ Minh, Nam Định, dựng khoảng năm 1305 thời Trần)
#
# Chạy (không cần mở giao diện Blender):
#   "F:/Blender/blender.exe" -b -P tools/blender/thap_pho_minh.py -- <ra.glb> [anh_xem_truoc.png] [file.blend]
#
# Bản 2 – dựng lại sau khi đối chiếu nguồn và ảnh thật (xem docs/tai-nguyen/thap-pho-minh-su-lieu.md):
#   - tháp cao 19,51 m, 14 tầng: nền và tầng 1 bằng đá, 13 tầng trên bằng gạch (Wikipedia "Chùa Phổ Minh (Nam Định)");
#   - bệ đá mỗi cạnh khoảng 5,2 m, hai lớp cánh sen (dưới chúc xuống, trên ngửa lên); sân tháp vuông 8,6 m,
#     thấp hơn mặt đất 0,45 m (báo Pháp luật);
#   - mỗi tầng trổ 4 cửa vòm cuốn, giữa các tầng là gờ mái; đỉnh hiện nay hình bút lông (Wikipedia);
#   - ảnh màu năm 2021 (Wikimedia Commons, "Pho Minh Pagoda during festival"): tháp màu xám sẫm phong hóa, tầng đá xám nhạt
#     có 4 trụ góc; lan can đá xám trắng có trụ quanh sân.
# Chiều cao, bề rộng từng tầng là ƯỚC LƯỢNG theo tỉ lệ trong ảnh, không phải số đo khảo cổ. GV Lịch sử cần xem lại.

import sys
import math
import bpy
import bmesh
import numpy as np

# ---------------- Tham số đầu vào ----------------
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT_GLB = argv[0] if argv else 'thap-pho-minh.glb'
OUT_PNG = argv[1] if len(argv) > 1 else ''
OUT_BLEND = argv[2] if len(argv) > 2 else ''

# ---------------- Kích thước (mét) ----------------
CAO_TONG = 19.51                     # tổng chiều cao (nguồn)
RONG_DA = 5.2                        # bề rộng tầng đá (nguồn: bệ đá mỗi cạnh ~5,2 m)
CAO_TANG_DA = 4.2                    # tầng 1 bằng đá (ước lượng theo ảnh: cao gần bằng bề rộng)
SO_TANG_GACH = 13
RONG_GACH_DAU, RONG_GACH_CUOI = 4.0, 1.8     # tầng gạch đầu / cuối (ảnh: ~0,77 và ~0,35 bề rộng tầng đá)
CAO_GACH_DAU, CAO_GACH_CUOI = 0.92, 0.60     # chiều cao thân tường tầng gạch đầu / cuối (tạm, sẽ co cho đủ 19,51 m)
SAN = 8.6                            # sân tháp vuông (nguồn)
SAU_SAN = 0.45                       # sân thấp hơn mặt đất (nguồn)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rng = np.random.default_rng(1305)          # cố định để lần nào chạy cũng ra cùng một kết quả


# ---------------- Ảnh bề mặt tự vẽ bằng code ----------------
def tao_anh(ten, rong, cao, ham_mau):
    y, x = np.mgrid[0:cao, 0:rong].astype(np.float32)
    r, g, b = ham_mau(x, y)
    rgba = np.stack([r, g, b, np.ones_like(r)], axis=-1)
    img = bpy.data.images.new(ten, rong, cao, alpha=False)
    img.pixels.foreach_set(np.clip(rgba, 0, 1).astype(np.float32).ravel())
    img.pack()
    return img


NHIEU = rng.random((512, 512)).astype(np.float32)
# vệt ố chảy dọc (nước mưa) – nhiễu kéo dài theo chiều đứng
VET = np.repeat(rng.random((1, 512)).astype(np.float32), 512, axis=0)
VET = np.clip((VET - 0.55) * 2.2, 0, 1) * (0.6 + 0.4 * np.linspace(1, 0, 512, dtype=np.float32)[:, None])


def mau_gach(x, y):
    """Gạch cũ xám sẫm phong hóa (ảnh 2021): viên xếp so le, mạch vữa nhạt, vệt ố chảy dọc."""
    hang = np.floor(y / (512 / 10))
    lech = (hang % 2) * (512 / 6)
    vx = ((x + lech) % (512 / 3)) / (512 / 3)
    vy = (y % (512 / 10)) / (512 / 10)
    vua = (vx < 0.035) | (vy < 0.1)
    cot = np.floor((x + lech) / (512 / 3))
    sac = (np.sin(hang * 12.9898 + cot * 78.233) * 43758.5453) % 1.0
    xi, yi = x.astype(int) % 512, y.astype(int) % 512
    k = 0.85 + 0.25 * sac + 0.12 * (NHIEU[yi, xi] - 0.5) - 0.35 * VET[yi, xi]
    co_so = np.array([0.36, 0.33, 0.30])                  # xám nâu sẫm
    r, g, b = co_so[0] * k, co_so[1] * k, co_so[2] * k
    m = 0.47 - 0.15 * VET[yi, xi]
    return np.where(vua, m, r), np.where(vua, m * 0.97, g), np.where(vua, m * 0.92, b)


def mau_da(x, y):
    """Đá xám nhạt, loang ố sẫm (tầng 1 và bệ)."""
    xi, yi = x.astype(int) % 512, y.astype(int) % 512
    v = 0.62 + 0.05 * np.sin(x / 37.0) * np.cos(y / 53.0) + 0.08 * (NHIEU[yi, xi] - 0.5) - 0.28 * VET[yi, xi]
    khoi = ((x % 256) < 3) | ((y % 170) < 3)              # mạch ghép khối đá
    v = np.where(khoi, v * 0.7, v)
    return v * 0.98, v * 0.97, v * 0.93


def mau_sen(x, y):
    """Dải cánh sen chạm nông trên bệ: cánh nhọn xếp liền nhau, viền sẫm."""
    u = (x % 128) / 128 - 0.5
    t = y / 512
    trong = np.abs(u) < 0.45 * np.sin(np.clip(t, 0, 1) * math.pi * 0.95) ** 0.6
    vien = trong & (np.abs(u) > 0.45 * np.sin(np.clip(t, 0, 1) * math.pi * 0.95) ** 0.6 - 0.06)
    xi, yi = x.astype(int) % 512, y.astype(int) % 512
    v = 0.60 + 0.06 * (NHIEU[yi, xi] - 0.5) - 0.2 * VET[yi, xi]
    v = np.where(trong, v + 0.05, v * 0.75)
    v = np.where(vien, v * 0.6, v)
    return v * 0.98, v * 0.97, v * 0.93


def vat_lieu(ten, anh=None, mau=(1, 1, 1), nham=0.85, kim_loai=0.0):
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Roughness'].default_value = nham
    bsdf.inputs['Metallic'].default_value = kim_loai
    if anh:
        tex = m.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image = anh
        m.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    else:
        bsdf.inputs['Base Color'].default_value = (*mau, 1)
    return m


# Vật liệu ẢNH THẬT (Poly Haven, CC0) – chọn và chỉnh màu cho khớp ảnh màu năm 2021 của tháp
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vat_lieu_that as vlt
VL_GACH = vlt.vat_lieu_pbr('GachXamPhongHoa', 'castle_brick_01', co_m=1.6, bao_hoa=0.35, sang=0.85)   # gạch cũ xám sẫm, rêu
VL_DIEM = vlt.vat_lieu_pbr('GoMaiGach', 'castle_brick_01', co_m=1.2, bao_hoa=0.25, sang=0.62)       # gờ mái sẫm hơn thân
VL_DA = vlt.vat_lieu_pbr('DaXam', 'clay_plaster', co_m=3.0, bao_hoa=0.08, sang=1.55, do_loi=1.5)     # đá phiến xám nhạt
VL_SEN = vlt.vat_lieu_pbr('DaChamSen', 'clay_plaster', co_m=2.0, bao_hoa=0.08, sang=1.45, do_loi=2.0)
VL_CUA = vlt.vat_lieu_mau('LongCua', (0.012, 0.010, 0.008), nham=1.0)   # lòng cửa tối (trên hologram thành ô trống)
VL_SAN = vlt.vat_lieu_pbr('SanGachBat', 'brick_pavement', co_m=2.0, bao_hoa=0.7, sang=1.1)
VL_LAN_CAN = vlt.vat_lieu_pbr('LanCanDa', 'clay_plaster', co_m=2.5, bao_hoa=0.05, sang=1.9)            # đá quét vôi xám trắng
VL_CO = vlt.vat_lieu_pbr('Co', 'grass_ground', co_m=4.0, bao_hoa=2.0, sang=1.0, nhuom=(0.62, 1.0, 0.45))


# ---------------- Hàm dựng khối (bmesh, không dùng toán tử giao diện) ----------------
cac_phan = []


def luoi(ten, ham, vl):
    bm = bmesh.new()
    ham(bm)
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(ten, me)
    scene.collection.objects.link(o)
    o.data.materials.append(vl)
    cac_phan.append(o)
    return o


def hop(ten, rx, ry, cao, z, vl, x=0.0, y=0.0):
    def ham(bm):
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(rx, ry, cao), verts=bm.verts)
        bmesh.ops.translate(bm, vec=(x, y, z + cao / 2), verts=bm.verts)
    return luoi(ten, ham, vl)


def chop_cut(ten, rong_duoi, rong_tren, cao, z, vl):
    def ham(bm):
        a, b = rong_duoi / 2, rong_tren / 2
        vs = [bm.verts.new(v) for v in [(-a, -a, z), (a, -a, z), (a, a, z), (-a, a, z),
                                        (-b, -b, z + cao), (b, -b, z + cao), (b, b, z + cao), (-b, b, z + cao)]]
        for f in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            bm.faces.new([vs[i] for i in f])
    return luoi(ten, ham, vl)


def cua_vom(ten, rong_tuong, rong, cao, z, sau=0.06):
    """Ô cửa vòm cuốn ở 4 mặt: tấm tối hình cửa vòm, lõm vào tường (nhô ra 1 cm để không chìm vào mặt tường)."""
    def ham(bm):
        r = rong / 2
        cao_than = cao - r
        bien = [(-r, 0), (r, 0), (r, cao_than)] + [(r * math.cos(a), cao_than + r * math.sin(a))
                                                   for a in np.linspace(0, math.pi, 9)[1:-1]] + [(-r, cao_than)]
        for g in range(4):
            goc = g * math.pi / 2
            ra = rong_tuong / 2 + 0.01
            c, s = math.cos(goc), math.sin(goc)
            # mặt phẳng cửa vuông góc với hướng (c, s); trục ngang là (-s, c)
            vs = [bm.verts.new((c * ra - s * u, s * ra + c * u, z + v)) for u, v in bien]
            bm.faces.new(vs)
    return luoi(ten, ham, VL_CUA)


def dai_canh_sen(ten, rong_duoi, rong_tren, z0, cao, chuc):
    """Dải cánh sen chạm nổi quanh bệ: mỗi cánh là một tấm cong nhọn nhô khỏi mặt bệ ~4 cm."""
    def ham(bm):
        for g in range(4):
            goc = g * math.pi / 2
            c, s_ = math.cos(goc), math.sin(goc)
            so = 14
            for k in range(so):
                vs = []
                for t, u in [(0.0, -0.5), (0.0, 0.5), (0.45, 0.48), (0.8, 0.28), (1.0, 0.0), (0.8, -0.28), (0.45, -0.48)]:
                    h = (1 - t) if chuc else t                       # cánh chúc: mũi chỉ xuống
                    r = rong_duoi / 2 + (rong_tren / 2 - rong_duoi / 2) * h + 0.02 + 0.05 * math.sin(t * math.pi)
                    rong_ngang = min(rong_duoi, rong_tren) * 0.97
                    ngang = -rong_ngang / 2 + rong_ngang * (k + 0.5 + u * 0.92) / so
                    vs.append(bm.verts.new((c * r - s_ * ngang, s_ * r + c * ngang, z0 + cao * (0.06 + 0.88 * h))))
                bm.faces.new(vs)
    return luoi(ten, ham, VL_SEN)


# ---------------- Sân trũng, mặt đất quanh sân, lan can đá ----------------
hop('MatSan', SAN, SAN, 0.10, -0.10, VL_SAN)
VANH = 2.2                                                # dải đất cỏ quanh sân (để thấy sân trũng)
for i, (rx, ry, x, y) in enumerate([(SAN + 2 * VANH, VANH, 0, (SAN + VANH) / 2), (SAN + 2 * VANH, VANH, 0, -(SAN + VANH) / 2),
                                    (VANH, SAN, (SAN + VANH) / 2, 0), (VANH, SAN, -(SAN + VANH) / 2, 0)]):
    hop(f'DatQuanh_{i}', rx, ry, SAU_SAN + 0.10, -0.10, VL_CO, x, y)
# tường kè quanh sân (đá) và lan can thấp có trụ ở góc và giữa cạnh
for i, (rx, ry, x, y) in enumerate([(SAN + 0.5, 0.25, 0, SAN / 2 + 0.125), (SAN + 0.5, 0.25, 0, -SAN / 2 - 0.125),
                                    (0.25, SAN, SAN / 2 + 0.125, 0), (0.25, SAN, -SAN / 2 - 0.125, 0)]):
    hop(f'LanCan_{i}', rx, ry, 0.75, SAU_SAN, VL_LAN_CAN, x, y)
    hop(f'MuLanCan_{i}', rx + 0.08, ry + 0.08, 0.08, SAU_SAN + 0.75, VL_LAN_CAN, x, y)
for x in (-1, 0, 1):
    for y in (-1, 0, 1):
        if x == 0 and y == 0:
            continue
        px, py = x * (SAN / 2 + 0.125), y * (SAN / 2 + 0.125)
        hop(f'Tru_{x}_{y}', 0.42, 0.42, 1.05, SAU_SAN, VL_LAN_CAN, px, py)
        hop(f'MuTru_{x}_{y}', 0.55, 0.55, 0.10, SAU_SAN + 1.05, VL_LAN_CAN, px, py)
        chop_cut(f'ChopTru_{x}_{y}', 0.45, 0.12, 0.22, SAU_SAN + 1.15, VL_LAN_CAN).location = (px, py, 0)

# ---------------- Bệ đá hai lớp cánh sen ----------------
z = 0.0
hop('BeDuoi', 6.6, 6.6, 0.22, z, VL_DA); z += 0.22
chop_cut('SenChuc', 6.3, 5.7, 0.38, z, VL_SEN)
dai_canh_sen('CanhSenChuc', 6.3, 5.7, z, 0.38, chuc=True); z += 0.38      # lớp sen dưới chúc xuống
hop('CoBe', 5.6, 5.6, 0.14, z, VL_DA); z += 0.14
chop_cut('SenNgua', 5.6, 6.0, 0.34, z, VL_SEN)
dai_canh_sen('CanhSenNgua', 5.6, 6.0, z, 0.34, chuc=False); z += 0.34     # lớp sen trên ngửa lên đỡ tầng 1
hop('MatBe', 6.0, 6.0, 0.08, z, VL_DA); z += 0.08

# ---------------- Tầng 1 bằng đá: thân lùi, 4 trụ góc, cửa vòm giữa mỗi mặt ----------------
z_da = z
hop('ThanTangDa', RONG_DA - 0.2, RONG_DA - 0.2, CAO_TANG_DA, z, VL_DA)
TRU = 0.62
for sx in (-1, 1):
    for sy in (-1, 1):
        hop(f'TruGoc_{sx}_{sy}', TRU, TRU, CAO_TANG_DA, z, VL_DA, sx * (RONG_DA - TRU) / 2, sy * (RONG_DA - TRU) / 2)
        hop(f'DauTru_{sx}_{sy}', TRU + 0.1, TRU + 0.1, 0.14, z + CAO_TANG_DA - 0.14, VL_DA, sx * (RONG_DA - TRU) / 2, sy * (RONG_DA - TRU) / 2)
cua_vom('CuaTangDa', RONG_DA - 0.2, 1.1, 2.5, z + 0.05)
for g in range(4):                                         # 2 trụ áp hai bên cửa mỗi mặt
    c, s_ = round(math.cos(g * math.pi / 2)), round(math.sin(g * math.pi / 2))
    for u in (-1.0, 1.0):
        x, y = c * (RONG_DA - 0.2) / 2 - s_ * u, s_ * (RONG_DA - 0.2) / 2 + c * u
        hop(f'TruAp_{g}_{u}', 0.36 if c else 0.4, 0.4 if c else 0.36, CAO_TANG_DA - 0.3, z, VL_DA, x, y)
hop('DaiTrenTangDa', RONG_DA - 0.05, RONG_DA - 0.05, 0.45, z + CAO_TANG_DA - 0.45, VL_DA)   # dải chạm trên đầu tầng đá
z += CAO_TANG_DA
# gờ mái tầng đá: rộng, 3 lớp nhô ra rồi thu vào
for lop, (r, c) in enumerate([(5.45, 0.12), (5.75, 0.12), (6.05, 0.14)]):
    hop(f'GoDa_{lop}', r, r, c, z, VL_DA); z += c
chop_cut('MaiDa', 6.05, RONG_GACH_DAU + 0.1, 0.34, z, VL_DIEM); z += 0.34

# ---------------- 13 tầng gạch: thân tường + cửa vòm 4 mặt + gờ mái xếp gạch giật cấp ----------------
def tang_gach(z_bat_dau, he_so_cao):
    """Dựng 13 tầng gạch từ z_bat_dau; trả về độ cao đỉnh. he_so_cao co giãn chiều cao để tổng đúng 19,51 m."""
    z = z_bat_dau
    phan = []
    for k in range(SO_TANG_GACH):
        t = k / (SO_TANG_GACH - 1)
        rong = RONG_GACH_DAU + (RONG_GACH_CUOI - RONG_GACH_DAU) * t
        rong_sau = RONG_GACH_DAU + (RONG_GACH_CUOI - RONG_GACH_DAU) * min(1, (k + 1) / (SO_TANG_GACH - 1))
        cao = (CAO_GACH_DAU + (CAO_GACH_CUOI - CAO_GACH_DAU) * t) * he_so_cao
        phan.append(('than', k, rong, cao, z)); z += cao
        nho = 0.09 + 0.05 * (1 - t)                         # gờ mái nhô ra (tầng dưới nhô nhiều hơn)
        for lop in range(3):
            phan.append(('go', k, rong + 2 * nho * (lop + 1), 0.075, z)); z += 0.075
        phan.append(('mai', k, (rong + 6 * nho, rong_sau + 0.08), 0.16, z)); z += 0.16
    return z, phan


DINH = 0.28 + 1.7                                           # bệ đỉnh + búp bút lông
z_dinh, _ = tang_gach(z, 1.0)
he_so = (CAO_TONG - DINH - z) / (z_dinh - z - SO_TANG_GACH * (3 * 0.075 + 0.16)) * 1.0
# chỉ co giãn phần thân tường, giữ nguyên độ dày gờ mái
he_so = (CAO_TONG - DINH - z - SO_TANG_GACH * (3 * 0.075 + 0.16)) / sum(
    CAO_GACH_DAU + (CAO_GACH_CUOI - CAO_GACH_DAU) * k / (SO_TANG_GACH - 1) for k in range(SO_TANG_GACH))
z_dinh, phan = tang_gach(z, he_so)
for loai, k, rong, cao, zz in phan:
    if loai == 'than':
        hop(f'ThanTang_{k + 2}', rong, rong, cao, zz, VL_GACH)
        cua_vom(f'CuaTang_{k + 2}', rong, min(0.55, rong * 0.14), cao * 0.62, zz + cao * 0.14)
    elif loai == 'go':
        hop(f'GoMai_{k + 2}_{zz:.2f}', rong, rong, cao, zz, VL_DIEM)
    else:
        chop_cut(f'Mai_{k + 2}', rong[0], rong[1], cao, zz, VL_DIEM)
z = z_dinh

# ---------------- Đỉnh: bệ vuông + búp hình bút lông (tiện tròn theo biên dạng) ----------------
hop('BeDinh', 1.0, 1.0, 0.16, z, VL_DIEM); z += 0.16
hop('CoDinh', 0.7, 0.7, 0.12, z, VL_DIEM); z += 0.12


def but_long(bm):
    bien = [(0.0, 0.0), (0.22, 0.0), (0.24, 0.10), (0.42, 0.22), (0.50, 0.40), (0.48, 0.62), (0.38, 0.86),
            (0.24, 1.10), (0.12, 1.36), (0.05, 1.56), (0.0, 1.70)]
    N = 12
    vong = []
    for r, h in bien:
        vong.append([bm.verts.new((r * math.cos(2 * math.pi * j / N), r * math.sin(2 * math.pi * j / N), z + h)) for j in range(N)])
    for a, b in zip(vong, vong[1:]):
        for j in range(N):
            bm.faces.new([a[j], a[(j + 1) % N], b[(j + 1) % N], b[j]])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)


luoi('BupButLong', but_long, VL_DIEM)
z += 1.7

# ---------------- Gộp, trải UV theo mét (gạch, đá đều kích thước) ----------------
bpy.ops.object.select_all(action='DESELECT')
for o in cac_phan:
    o.select_set(True)
bpy.context.view_layer.objects.active = cac_phan[0]
bpy.ops.object.join()
thap = bpy.context.active_object
thap.name = 'ThapPhoMinh'
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.cube_project(cube_size=1.0, scale_to_bounds=False, correct_aspect=False)
bpy.ops.object.mode_set(mode='OBJECT')
# dải cánh sen: kéo ảnh vừa đúng chiều cao dải (1 ô ảnh = 1 dải), 8 cánh mỗi mét
me = thap.data
uv = me.uv_layers.active.data
i_sen = [i for i, m in enumerate(me.materials) if m.name.startswith('DaiCanhSen')]
for p in me.polygons:
    if p.material_index in i_sen and abs(p.normal.z) < 0.9:
        zs = [me.vertices[v].co.z for v in p.vertices]
        z0, z1 = min(zs), max(zs)
        for li, vi in zip(p.loop_indices, p.vertices):
            co = me.vertices[vi].co
            ngang = co.x if abs(p.normal.y) > abs(p.normal.x) else co.y
            uv[li].uv = (ngang * 2.0, (co.z - z0) / max(z1 - z0, 1e-3) if p.normal.z > -0.5 else 1 - (co.z - z0) / max(z1 - z0, 1e-3))

so_tg = sum(len(p.vertices) - 2 for p in me.polygons)
print(f'[thap_pho_minh] cao {z:.2f} m (nguồn 19,51 m), {len(me.polygons)} mặt, khoảng {so_tg} tam giác')

# ---------------- Nướng vật liệu ảnh thật + AO vào 1 bộ ảnh, xuất GLB ----------------
# vát nhẹ mọi cạnh 2 cm để bắt sáng như gạch đá thật (không còn cạnh sắc kiểu đồ chơi)
vat = thap.modifiers.new('VatCanh', 'BEVEL'); vat.width = 0.02; vat.segments = 1; vat.limit_method = 'ANGLE'
bpy.context.view_layer.objects.active = thap
bpy.ops.object.modifier_apply(modifier=vat.name)
so_tg = sum(len(p.vertices) - 2 for p in me.polygons)
print(f'[thap_pho_minh] sau khi vát cạnh: khoảng {so_tg} tam giác; đang nướng ánh sáng…')
vlt.nuong_va_xuat(thap, OUT_GLB, kich_thuoc=2048, mau_ao=32)
print('[thap_pho_minh] đã xuất', OUT_GLB)

# ---------------- Ảnh xem trước (tùy chọn), góc gần giống ảnh 2021 ----------------
if OUT_PNG:
    bpy.ops.object.camera_add(location=(-17, -24, 4.5))
    cam = bpy.context.active_object
    huong = (0, 0, z * 0.45)
    d = [huong[i] - cam.location[i] for i in range(3)]
    cam.rotation_euler = (math.atan2(math.hypot(d[0], d[1]), -d[2]), 0, math.atan2(d[1], d[0]) - math.pi / 2)
    cam.data.lens = 30
    scene.camera = cam
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(45), 0, math.radians(-35)))
    bpy.context.active_object.data.energy = 3.5
    scene.world = bpy.data.worlds.new('nen')
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.62, 0.72, 1)
    scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.8
    scene.render.engine = 'BLENDER_EEVEE'
    scene.view_settings.view_transform = 'Standard'
    scene.render.resolution_x, scene.render.resolution_y = 720, 960
    scene.render.filepath = OUT_PNG
    bpy.ops.render.render(write_still=True)
    print('[thap_pho_minh] đã chụp', OUT_PNG)

if OUT_BLEND:
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print('[thap_pho_minh] đã lưu', OUT_BLEND)
