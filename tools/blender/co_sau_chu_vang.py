# co_sau_chu_vang.py – Lá cờ thêu sáu chữ vàng của Trần Quốc Toản (mô hình minh họa, giống thật)
#
# Chạy:  blender -b -P tools/blender/co_sau_chu_vang.py -- <ra.glb> [anh_xem_truoc.png]
#
# Căn cứ (xem docs/tai-nguyen/co-sau-chu-vang-su-lieu.md – CHỜ GV LỊCH SỬ DUYỆT):
#   - Sáu chữ "破強敵報皇恩" (Phá cường địch, báo hoàng ân – phá giặc mạnh, báo ơn vua).
#   - Màu cờ đỏ, chữ thêu vàng theo truyện "Lá cờ thêu sáu chữ vàng" (Nguyễn Huy Tưởng): chi tiết VĂN HỌC, không phải sử liệu.
#   - Kiểu cán, chân cờ, mũi giáo, cách xếp chữ (2 cột, đọc từ phải sang trái) là phỏng đoán minh họa.
# Vật liệu: lụa crepe_satin, đá mossy_rock (ảnh thật CC0, Poly Haven), vân gỗ thủ tục; nướng về ảnh gọn cho Pi.
# Cờ bay: 2 khóa hình (sin, cos) trộn theo thời gian → sóng chạy dọc lá cờ, lặp liền mạch 2 giây.

import math
import os
import sys

import bmesh
import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vat_lieu_that as vlt                                            # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
RA = argv[0] if argv else 'co-sau-chu-vang.glb'
ANH = argv[1] if len(argv) > 1 else None

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 24
CHU_KY = 48                                                             # 2 giây một vòng sóng
sc.frame_start, sc.frame_end = 0, CHU_KY

# ---- Kích thước (mét) ----
CAO_CAN = 2.9          # cán cờ
R_CAN = 0.022
RONG_CO = 1.10         # lá cờ: ngang
CAO_CO = 1.45          #         dọc
DINH_CO = 2.72         # mép trên lá cờ
CHU = '破強敵報皇恩'
FONT = 'C:/Windows/Fonts/simsun.ttc'


def tao_vat(ten, me):
    o = bpy.data.objects.new(ten, me)
    sc.collection.objects.link(o)
    return o


def luoi(ten, dinh, mat, vls, uv=None, min_=True):
    me = bpy.data.meshes.new(ten)
    me.from_pydata([tuple(map(float, v)) for v in dinh], [], [m for m, _ in mat])
    for v in vls:
        me.materials.append(v)
    me.polygons.foreach_set('material_index', [i for _, i in mat])
    if uv is not None:
        lop = me.uv_layers.new(name='UVMap')
        idx = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', idx)
        lop.data.foreach_set('uv', np.asarray(uv, np.float32)[idx].ravel())
    if min_:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.update()
    return me


def tien(profile, canh, mi, d, f, cx=0.0, cy=0.0):
    """Khối tròn xoay từ biên dạng [(bán kính, z)]."""
    b = len(d)
    for r, z in profile:
        for k in range(canh):
            a = 2 * math.pi * k / canh
            d.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    for i in range(len(profile) - 1):
        for k in range(canh):
            f.append(((b + i * canh + k, b + i * canh + (k + 1) % canh, b + (i + 1) * canh + (k + 1) % canh, b + (i + 1) * canh + k), mi))
    f.append((tuple(b + k for k in range(canh - 1, -1, -1)), mi))
    f.append((tuple(b + (len(profile) - 1) * canh + k for k in range(canh)), mi))


# =====================================================================
# 1. MẶT NẠ CHỮ: dựng chữ bằng font rồi tự tô (raster) vào ảnh 2048 theo lưới UV lá cờ
# =====================================================================
KT = 2048


def tam_giac_chu(ky_tu):
    """Các tam giác (2D) của một chữ, đã chuẩn hóa về ô vuông [0,1]."""
    cu = bpy.data.curves.new('c', 'FONT'); cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.body = ky_tu
    o = bpy.data.objects.new('c', cu); sc.collection.objects.link(o)
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    tg = np.array([[(v.co.x, v.co.y) for v in fa.verts] for fa in bm.faces], np.float64)
    bm.free(); o.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
    mn, mx = tg.reshape(-1, 2).min(0), tg.reshape(-1, 2).max(0)
    co = (mx - mn).max()
    return (tg - (mn + mx) / 2) / co + 0.5                              # giữ tỉ lệ, đặt giữa ô


def mat_na_chu():
    """Ảnh mặt nạ: hàng 0 = mép DƯỚI lá cờ (quy ước ảnh Blender). Cột phải (sát cán) đọc trước."""
    nen = np.zeros((KT, KT), np.float32)
    o_px = KT * 0.29                                                    # cỡ ô chữ
    cot = [(0.73, CHU[0:3]), (0.27, CHU[3:6])]                         # u giữa cột: phải (gần cán) trước
    for u_giua, ba_chu in cot:
        for i, ch in enumerate(ba_chu):
            v_giua = 0.83 - i * 0.33                                    # từ trên xuống
            tam = np.zeros((KT, KT), np.float32)
            for t in tam_giac_chu(ch):
                p = t * o_px + (u_giua * KT - o_px / 2, v_giua * KT - o_px / 2)
                a0 = np.clip(np.floor(p.min(0)).astype(int), 0, KT - 1); a1 = np.clip(np.ceil(p.max(0)).astype(int), 0, KT)
                if a1[0] <= a0[0] or a1[1] <= a0[1]:
                    continue
                X, Y = np.meshgrid(np.arange(a0[0], a1[0]) + 0.5, np.arange(a0[1], a1[1]) + 0.5)
                def canh(p1, p2):
                    return (p2[0] - p1[0]) * (Y - p1[1]) - (p2[1] - p1[1]) * (X - p1[0])
                e0, e1, e2 = canh(p[0], p[1]), canh(p[1], p[2]), canh(p[2], p[0])
                trong = ((e0 >= 0) & (e1 >= 0) & (e2 >= 0)) | ((e0 <= 0) & (e1 <= 0) & (e2 <= 0))
                tam[a0[1]:a1[1], a0[0]:a1[0]] = np.maximum(tam[a0[1]:a1[1], a0[0]:a1[0]], trong.astype(np.float32))
            nen = np.maximum(nen, tam)
    # Ảnh UV vuông nhưng lá cờ chữ nhật: nén chữ theo chiều dọc cho khỏi bị kéo dài
    ty = RONG_CO / CAO_CO
    yy = (np.arange(KT) + 0.5) / KT
    nguon = np.clip(((yy - 0.5) / ty + 0.5) * KT, 0, KT - 1).astype(int)
    nen = nen[nguon, :]
    # làm mịn mép (khử răng cưa)
    for _ in range(2):
        nen = (nen + np.roll(nen, 1, 0) + np.roll(nen, -1, 0) + np.roll(nen, 1, 1) + np.roll(nen, -1, 1)) / 5
    return nen


def anh_du_lieu(ten, a):
    img = bpy.data.images.new(ten, a.shape[1], a.shape[0], alpha=False, float_buffer=True)
    img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(np.concatenate([np.repeat(a[..., None], 3, -1), np.ones(a.shape + (1,), np.float32)], -1).ravel())
    img.pack()
    return img


MN = mat_na_chu()
# độ nổi đường thêu: mặt nạ làm mờ thêm (chỉ vàng nổi phồng ở giữa nét)
MO = MN.copy()
for _ in range(6):
    MO = (MO + np.roll(MO, 1, 0) + np.roll(MO, -1, 0) + np.roll(MO, 1, 1) + np.roll(MO, -1, 1)) / 5
ANH_MN = anh_du_lieu('mat_na_chu', MN)
ANH_NOI = anh_du_lieu('noi_chu', np.minimum(MN, MO * 1.6))
print(f'[co] mặt nạ chữ: {float((MN > 0.5).mean()) * 100:.1f}% diện tích cờ')


# =====================================================================
# 2. VẬT LIỆU
# =====================================================================
def vl_co():
    """Lụa đỏ (ảnh lụa thật) + chữ thêu chỉ vàng nổi (sợi chỉ chạy chéo) + đường viền may sẫm."""
    m = bpy.data.materials.new('LuaDoThenVang'); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    uv = n.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
    ma = n.new('ShaderNodeMapping'); ma.inputs['Scale'].default_value = (RONG_CO / 0.22, CAO_CO / 0.22, 1)
    l.new(uv.outputs['UV'], ma.inputs['Vector'])
    def anh_lua(tep, du_lieu):
        t = n.new('ShaderNodeTexImage'); t.image = vlt._anh(os.path.join(vlt.THU_MUC_VAT_LIEU, 'crepe_satin', tep), du_lieu)
        l.new(ma.outputs['Vector'], t.inputs['Vector']); return t.outputs['Color']
    def anh_uv(img):
        t = n.new('ShaderNodeTexImage'); t.image = img; t.extension = 'EXTEND'
        l.new(uv.outputs['UV'], t.inputs['Vector']); return t.outputs['Color']
    def tron(f, a, b_, kieu='MIX'):
        x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = kieu
        for o, v in ((x.inputs[0], f), (x.inputs[6], a), (x.inputs[7], b_)):
            if isinstance(v, (int, float)):
                o.default_value = v
            elif isinstance(v, tuple):
                o.default_value = (*v, 1)
            else:
                l.new(v, o)
        return x.outputs[2]
    lua = anh_lua('mau.jpg', False)
    bw = n.new('ShaderNodeRGBToBW'); l.new(lua, bw.inputs['Color'])
    do = tron(1.0, (0.42, 0.012, 0.010), bw.outputs['Val'], 'MULTIPLY')                 # đỏ son thẫm
    do = tron(1.0, do, (1.35, 1.35, 1.35), 'MULTIPLY')
    # viền may: dải sẫm 2,5 cm quanh mép
    tc = n.new('ShaderNodeSeparateXYZ'); l.new(uv.outputs['UV'], tc.inputs['Vector'])
    def mep(v, rong):
        a = n.new('ShaderNodeMath'); a.operation = 'PINGPONG'; a.inputs[1].default_value = 0.5; l.new(v, a.inputs[0])
        c = n.new('ShaderNodeMath'); c.operation = 'LESS_THAN'; c.inputs[1].default_value = rong; l.new(a.outputs[0], c.inputs[0])
        return c.outputs[0]
    vien = n.new('ShaderNodeMath'); vien.operation = 'MAXIMUM'
    l.new(mep(tc.outputs['X'], 0.025 / RONG_CO), vien.inputs[0]); l.new(mep(tc.outputs['Y'], 0.025 / CAO_CO), vien.inputs[1])
    do = tron(vien.outputs[0], do, tron(1.0, do, (0.55, 0.45, 0.45), 'MULTIPLY'))
    # chỉ vàng: sợi chạy chéo (sóng mảnh) làm sáng tối xen kẽ
    soi = n.new('ShaderNodeTexWave'); soi.wave_type = 'BANDS'; soi.bands_direction = 'DIAGONAL'
    soi.inputs['Scale'].default_value = 260.0; soi.inputs['Distortion'].default_value = 0.6
    l.new(uv.outputs['UV'], soi.inputs['Vector'])
    vang = tron(soi.outputs['Fac'], (0.60, 0.34, 0.03), (0.98, 0.70, 0.14))
    chu = anh_uv(ANH_MN)
    sep = n.new('ShaderNodeSeparateColor'); l.new(chu, sep.inputs['Color'])
    mau = tron(sep.outputs[0], do, vang)
    l.new(mau, b.inputs['Base Color'])
    # độ nhám: lụa 0,45, chỉ vàng bóng 0,28
    nh = n.new('ShaderNodeMix'); nh.data_type = 'FLOAT'
    l.new(sep.outputs[0], nh.inputs[0]); nh.inputs[2].default_value = 0.45; nh.inputs[3].default_value = 0.28
    l.new(nh.outputs[0], b.inputs['Roughness'])
    # lồi lõm: nếp lụa (ảnh) + chữ thêu nổi + sợi chỉ
    noi = n.new('ShaderNodeSeparateColor'); l.new(anh_uv(ANH_NOI), noi.inputs['Color'])
    cao = n.new('ShaderNodeMath'); cao.operation = 'MULTIPLY_ADD'
    l.new(soi.outputs['Fac'], cao.inputs[0]); l.new(sep.outputs[0], cao.inputs[1]); l.new(noi.outputs[0], cao.inputs[2])
    bu = n.new('ShaderNodeBump'); bu.inputs['Distance'].default_value = 0.002; bu.inputs['Strength'].default_value = 0.9
    l.new(cao.outputs[0], bu.inputs['Height'])
    nm = n.new('ShaderNodeNormalMap'); nm.uv_map = 'UVMap'; nm.inputs['Strength'].default_value = 0.6
    l.new(anh_lua('phap_tuyen.jpg', True), nm.inputs['Color']); l.new(nm.outputs['Normal'], bu.inputs['Normal'])
    l.new(bu.outputs['Normal'], b.inputs['Normal'])
    return m


VL_CO = vl_co()
VL_CAN = vlt.vat_lieu_go('CanSonThen', (0.16, 0.035, 0.02), toa_do='vat_the', co_van=3.0, nham=0.35)   # gỗ sơn son thẫm
VL_DONG = vlt.vat_lieu_mau('DongGiao', (0.42, 0.27, 0.12), nham=0.35, kim=1.0)                         # mũi giáo đồng
VL_TUA = vlt.vat_lieu_mau('TuaDo', (0.45, 0.02, 0.015), nham=0.8)
VL_DA = vlt.vat_lieu_pbr('ChanDa', 'mossy_rock', co_m=0.6, bao_hoa=0.45, sang=0.95, toa_do='vat_the')
VL_DAY = vlt.vat_lieu_mau('DayBuoc', (0.55, 0.45, 0.30), nham=0.9)

# =====================================================================
# 3. CÁN, MŨI GIÁO, TUA, CHÂN ĐÁ
# =====================================================================
d, f = [], []
tien([(R_CAN, 0.0), (R_CAN, CAO_CAN)], 16, 0, d, f)                                         # cán
tien([(R_CAN * 1.5, CAO_CAN), (R_CAN * 1.6, CAO_CAN + 0.05), (R_CAN * 1.2, CAO_CAN + 0.08)], 16, 1, d, f)   # khâu đồng
# mũi giáo dẹt hình lá (2 mặt) bằng đồng
b0 = len(d)
mui = [(0.0, CAO_CAN + 0.08), (0.035, CAO_CAN + 0.13), (0.028, CAO_CAN + 0.22), (0.0, CAO_CAN + 0.33)]
for x, z in mui:
    d += [(x, 0.006, z), (-x, 0.006, z), (x, -0.006, z), (-x, -0.006, z)]
for i in range(len(mui) - 1):
    a, c = b0 + 4 * i, b0 + 4 * (i + 1)
    f += [((a, a + 1, c + 1, c), 1), ((a + 3, a + 2, c + 2, c + 3), 1), ((a + 2, a, c, c + 2), 1), ((a + 1, a + 3, c + 3, c + 1), 1)]
# tua đỏ dưới khâu đồng: nhiều sợi rủ xuống
r_ = np.random.default_rng(3)
for k in range(18):
    a = 2 * math.pi * k / 18
    x, y = (R_CAN * 1.7) * math.cos(a), (R_CAN * 1.7) * math.sin(a)
    dai = r_.uniform(0.14, 0.2)
    b = len(d)
    d += [(x - 0.004, y, CAO_CAN + 0.02), (x + 0.004, y, CAO_CAN + 0.02), (x * 1.5, y * 1.5 + 0.0, CAO_CAN + 0.02 - dai)]
    f.append(((b, b + 1, b + 2), 2))
# dây buộc cờ vào cán (5 vòng)
for k in range(5):
    z = DINH_CO - 0.02 - k * (CAO_CO - 0.04) / 4
    tien([(R_CAN * 1.25, z - 0.012), (R_CAN * 1.25, z + 0.012)], 12, 4, d, f)
# chân đá đẽo
dc = [(0.30, 0.0), (0.30, 0.10), (0.26, 0.13), (0.20, 0.16), (0.17, 0.30), (0.20, 0.33), (0.20, 0.36), (0.06, 0.38)]
tien(dc, 8, 3, d, f)
CAN = tao_vat('CanCo', luoi('CanCo', d, f, [VL_CAN, VL_DONG, VL_TUA, VL_DA, VL_DAY], min_=False))
for pl in CAN.data.polygons:                                                   # cán, chân đá tròn mịn
    pl.use_smooth = pl.material_index in (0, 1, 4)

# =====================================================================
# 4. LÁ CỜ: lưới mịn, nếp rủ tĩnh + 2 khóa hình cho cờ bay
# =====================================================================
NX, NZ = 46, 60
d, uv = [], []
for j in range(NZ + 1):
    for i in range(NX + 1):
        u, v = i / NX, j / NZ                                                   # u=0 mép ngoài (trái), u=1 sát cán
        x = -R_CAN - (1 - u) * RONG_CO
        z = DINH_CO - CAO_CO + v * CAO_CO
        xa = 1 - u                                                              # cách cán (0..1)
        y = 0.035 * xa * math.sin(2 * math.pi * (1.3 * xa) + 1.7 * v) + 0.012 * math.sin(9 * xa + 4 * v)
        z -= 0.07 * xa ** 2 * (1.2 - v)                                         # góc ngoài rủ xuống
        d.append((x, y, z)); uv.append((u, v))
mat = []
for j in range(NZ):
    for i in range(NX):
        a = j * (NX + 1) + i
        mat.append(((a, a + 1, a + NX + 2, a + NX + 1), 0))
CO = tao_vat('LaCo', luoi('LaCo', d, mat, [VL_CO], uv=uv))

# =====================================================================
# 5. NƯỚNG ẢNH (Cycles) rồi thêm khóa hình cho cờ bay
# =====================================================================
vlt.nuong_tai_cho(CO, 2048, mau_ao=24, uv_san='UVMap', an=[], ao_xa=0.15, ten='LaCo')
vlt.nuong_tai_cho(CAN, 1024, mau_ao=24, an=[CO], ao_xa=0.1, ten='CanCo', nham=False)
CO.data.materials[0].use_backface_culling = False                              # nhìn được cả mặt sau


def them_khoa(ten, ham):
    k = CO.shape_key_add(name=ten, from_mix=False)
    k.slider_min, k.slider_max = -1.0, 1.0
    for idx, (u, v) in enumerate(uv):
        xa = 1 - u
        k.data[idx].co = k.data[idx].co + __import__('mathutils').Vector(ham(xa, v))
    return k


CO.shape_key_add(name='Goc', from_mix=False)
BIEN = lambda xa: 0.11 * xa ** 1.3                                             # sát cán gần như đứng yên
SONG = lambda xa, v: 2 * math.pi * (1.6 * xa - 0.35 * v)
K1 = them_khoa('Sin', lambda xa, v: (0.0, BIEN(xa) * math.sin(SONG(xa, v)), -0.02 * xa * math.sin(SONG(xa, v))))
K2 = them_khoa('Cos', lambda xa, v: (0.0, BIEN(xa) * math.cos(SONG(xa, v)), -0.02 * xa * math.cos(SONG(xa, v))))
for fr in range(0, CHU_KY + 1, 2):
    t = 2 * math.pi * fr / CHU_KY
    K1.value = math.cos(t); K1.keyframe_insert('value', frame=fr)               # y = A·sin(kx − ωt)
    K2.value = -math.sin(t); K2.keyframe_insert('value', frame=fr)

# =====================================================================
# 6. XUẤT glTF + ẢNH XEM TRƯỚC
# =====================================================================
tam_giac = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in (CO, CAN))
print(f'[co] {tam_giac} tam giác')
bpy.ops.object.select_all(action='DESELECT')
CO.select_set(True); CAN.select_set(True)
bpy.ops.export_scene.gltf(filepath=RA, export_format='GLB', use_selection=True, export_yup=True, export_apply=False,
                          export_animations=True, export_morph=True, export_image_format='JPEG', export_jpeg_quality=88)
print('[co] đã xuất', RA)

if ANH:
    sc.frame_set(10)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = 50
    cam.location = (-1.2, -4.6, 2.0)
    import mathutils
    cam.rotation_euler = (mathutils.Vector((-0.45, 0, 1.75)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sc.collection.objects.link(sun)
    sun.data.energy = 4.0; sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-30))
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.62, 0.72, 1)
    sc.render.engine = 'BLENDER_EEVEE'
    sc.view_settings.view_transform = 'AgX'
    sc.render.resolution_x, sc.render.resolution_y = 900, 1100
    sc.render.filepath = ANH
    bpy.ops.render.render(write_still=True)
