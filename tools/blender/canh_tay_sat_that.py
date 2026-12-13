# canh_tay_sat_that.py – Cánh tay thích chữ "Sát Thát" (殺韃) của quân Trần (mô hình minh họa, giống thật)
#
# Chạy:  blender -b -P tools/blender/canh_tay_sat_that.py -- <generic_man.glb> <ra.glb> [anh_xem_truoc.png]
#
# Nguồn hình người: "Generic Man" – Scanlab Photogrammetry Inc. (Sketchfab, CC BY 4.0), bản quét người thật.
#   Chỉ lấy cẳng tay + bàn tay, chỉnh màu da (rám nắng), thêm hình xăm, ống tay áo và đế gỗ → ghi công đầy đủ.
# Căn cứ (xem docs/tai-nguyen/canh-tay-sat-that-su-lieu.md – CHỜ GV LỊCH SỬ DUYỆT):
#   - Năm 1285, quân sĩ nhà Trần thích lên cánh tay hai chữ "Sát Thát" (giết giặc Thát – tức quân Nguyên Mông).
#   - Vị trí hình xăm (mặt ngoài cẳng tay), kiểu chữ (chữ in Tống thể), màu mực chàm là PHỎNG ĐOÁN minh họa.
# Vật liệu: da = ảnh quét thật; vải áo thủ tục; gỗ thủ tục; nướng về 1 bộ ảnh 2048 cho Raspberry Pi.

import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vat_lieu_that as vlt                                            # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
NGUOI = argv[0]
RA = argv[1] if len(argv) > 1 else 'canh-tay-sat-that.glb'
ANH = argv[2] if len(argv) > 2 else None

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

CHU = '殺韃'
FONT = 'C:/Windows/Fonts/simsun.ttc'
DAI_GIU = 0.47          # giữ đoạn dài bao nhiêu tính từ đầu ngón tay (m): bàn tay ~0.19 + cẳng tay ~0.28
NANG = 0.08             # nâng chỗ cắt lên trong ống tay áo
CAO_DE = 0.045          # đế gỗ
DINH_AO = 0.15          # mép trên ống tay áo (che chỗ cắt)


def tao_vat(ten, me):
    o = bpy.data.objects.new(ten, me)
    sc.collection.objects.link(o)
    return o


# =====================================================================
# 1. NHẬP BẢN QUÉT, GỘP, ĐỔI ĐƠN VỊ (bản gốc tính theo đơn vị 0,1 m)
# =====================================================================
bpy.ops.import_scene.gltf(filepath=NGUOI)
ms = [o for o in sc.objects if o.type == 'MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in ms:
    o.select_set(True)
bpy.context.view_layer.objects.active = ms[0]
bpy.ops.object.join()
tay = bpy.context.view_layer.objects.active
tay.name = 'CanhTay'
mw = tay.matrix_world.copy()
tay.parent = None
tay.data.transform(Matrix.Diagonal((0.1, 0.1, 0.1, 1.0)) @ mw)
tay.matrix_world = Matrix.Identity(4)
for o in list(sc.objects):
    if o is not tay:
        bpy.data.objects.remove(o)

me = tay.data
n = len(me.vertices)
P = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3).astype(np.float64)
print(f'[satthat] người cao {P[:, 2].max():.2f} m, {len(me.polygons)} mặt')

# =====================================================================
# 2. TÌM TRỤC CÁNH TAY TRÁI (x > 0) VÀ CẮT LẤY CẲNG TAY + BÀN TAY
# =====================================================================
chon = (P[:, 0] > 0.25) & (P[:, 2] > 0.70) & (P[:, 2] < 1.45)
A = P[chon]
tam = A.mean(0)
_, _, vt = np.linalg.svd(A - tam, full_matrices=False)
truc = vt[0] / np.linalg.norm(vt[0])
if truc[2] > 0:                       # hướng từ vai xuống bàn tay
    truc = -truc
t = (P - tam) @ truc
r = np.linalg.norm((P - tam) - np.outer(t, truc), axis=1)
dau_ngon = t[chon].max()
cat = dau_ngon - DAI_GIU
giu = (P[:, 0] > 0.20) & (t >= cat) & (r < 0.11)
print(f'[satthat] trục tay {np.round(truc, 3)}, giữ {int(giu.sum())}/{n} đỉnh')

bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not giu[v.index]], context='VERTS')
# bản quét tách rời theo vùng ảnh (cẳng tay / bàn tay ở 2 ảnh khác nhau) → hàn đỉnh trùng
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0006)
# bỏ mảnh vụn rời (nếu có) – chỉ giữ khối liền lớn nhất
bm.verts.ensure_lookup_table()
da_tham = set(); khoi = []
for v in bm.verts:
    if v.index in da_tham:
        continue
    ngan = [v]; cum = []
    da_tham.add(v.index)
    while ngan:
        x = ngan.pop(); cum.append(x)
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in da_tham:
                da_tham.add(y.index); ngan.append(y)
    khoi.append(cum)
khoi.sort(key=len, reverse=True)
for cum in khoi[1:]:
    bmesh.ops.delete(bm, geom=cum, context='VERTS')
bm.to_mesh(me); bm.free()

# Đặt lại: trục tay → +Z (bàn tay giơ lên), chỗ cắt ở z = NANG, mặt ngoài cẳng tay (+X cũ) quay ra phía người xem (−Y)
P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3).astype(np.float64)
t = (P - tam) @ truc
vong = P[t < cat + 0.012]
goc_cat = vong.mean(0)
a = Vector(truc)                       # khuỷu → ngón tay
q = a.rotation_difference(Vector((0, 0, 1)))
R1 = q.to_matrix().to_4x4()
ngoai = R1 @ Vector((1, 0, 0)); ngoai.z = 0; ngoai.normalize()
R2 = Matrix.Rotation(-math.pi / 2 - math.atan2(ngoai.y, ngoai.x), 4, 'Z')
M = Matrix.Translation((0, 0, CAO_DE + NANG)) @ R2 @ R1 @ Matrix.Translation(-Vector(goc_cat))
me.transform(M)
print(f'[satthat] hướng mặt ngoài sau xoay: {tuple(round(c, 2) for c in (R2 @ ngoai))}')
P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3)
day = P[P[:, 2] < CAO_DE + NANG + 0.015]
R_CAT = float(np.linalg.norm(day[:, :2], axis=1).max())
print(f'[satthat] cao tay {P[:, 2].max() - P[:, 2].min():.3f} m, bán kính chỗ cắt {R_CAT:.3f} m')

# =====================================================================
# 3. MẶT NẠ CHỮ XĂM 殺韃 (xếp dọc, đọc từ trên xuống)
# =====================================================================
KR, KC = 512, 1024


def tam_giac_chu(ky_tu):
    cu = bpy.data.curves.new('c', 'FONT'); cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.body = ky_tu
    o = bpy.data.objects.new('c', cu); sc.collection.objects.link(o)
    m2 = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    b2 = bmesh.new(); b2.from_mesh(m2); bmesh.ops.triangulate(b2, faces=b2.faces[:])
    tg = np.array([[(v.co.x, v.co.y) for v in fa.verts] for fa in b2.faces], np.float64)
    b2.free(); o.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
    if len(tg) == 0:
        raise RuntimeError(f'Font thiếu chữ {ky_tu}')
    mn, mx = tg.reshape(-1, 2).min(0), tg.reshape(-1, 2).max(0)
    return (tg - (mn + mx) / 2) / (mx - mn).max() + 0.5


def mat_na():
    nen = np.zeros((KC, KR), np.float32)
    o_px = KR * 0.92
    for i, ch in enumerate(CHU):
        v_giua = 0.75 - i * 0.5                                         # hàng ảnh 0 = dưới
        for tg in tam_giac_chu(ch):
            p = tg * o_px + (KR / 2 - o_px / 2, v_giua * KC - o_px / 2)
            a0 = np.clip(np.floor(p.min(0)).astype(int), 0, [KR - 1, KC - 1]); a1 = np.clip(np.ceil(p.max(0)).astype(int), 0, [KR, KC])
            if a1[0] <= a0[0] or a1[1] <= a0[1]:
                continue
            X, Y = np.meshgrid(np.arange(a0[0], a1[0]) + 0.5, np.arange(a0[1], a1[1]) + 0.5)
            def canh(p1, p2):
                return (p2[0] - p1[0]) * (Y - p1[1]) - (p2[1] - p1[1]) * (X - p1[0])
            e0, e1, e2 = canh(p[0], p[1]), canh(p[1], p[2]), canh(p[2], p[0])
            trong = ((e0 >= 0) & (e1 >= 0) & (e2 >= 0)) | ((e0 <= 0) & (e1 <= 0) & (e2 <= 0))
            nen[a0[1]:a1[1], a0[0]:a1[0]] = np.maximum(nen[a0[1]:a1[1], a0[0]:a1[0]], trong.astype(np.float32))
    # mực thấm loang nhẹ dưới da: làm nhòe mép, nét không đều
    rng = np.random.default_rng(7)
    for _ in range(3):
        nen = (nen + np.roll(nen, 1, 0) + np.roll(nen, -1, 0) + np.roll(nen, 1, 1) + np.roll(nen, -1, 1)) / 5
    nen *= 0.80 + 0.20 * rng.random(nen.shape).astype(np.float32)
    return np.clip(nen * 1.15, 0, 1)


MN = mat_na()
img_mn = bpy.data.images.new('mat_na_xam', KR, KC, alpha=False, float_buffer=True)
img_mn.colorspace_settings.name = 'Non-Color'
img_mn.pixels.foreach_set(np.concatenate([np.repeat(MN[..., None], 3, -1), np.ones(MN.shape + (1,), np.float32)], -1).ravel())
img_mn.pack()

# Vị trí chữ trên cẳng tay (tọa độ vật thể): giữa cẳng tay, mỗi chữ ~4,4 cm
Z_CHU = CAO_DE + NANG + 0.135
CAO_KHOI = 0.10                        # cao cả 2 chữ
RONG_KHOI = CAO_KHOI / 2


# =====================================================================
# 4. VẬT LIỆU DA: ảnh quét thật → rám nắng + hình xăm mực chàm
# =====================================================================
def vat_lieu_da(m):
    nt = m.node_tree; nd = nt.nodes; lk = nt.links
    anh_mau = anh_nt = None
    for x in nd:
        if x.type == 'TEX_IMAGE' and x.image:
            for l in x.outputs[0].links:
                if l.to_socket.name == 'Base Color':
                    anh_mau = x
                if l.to_node.type == 'NORMAL_MAP':
                    anh_nt = x
    for x in list(nd):
        if x not in (anh_mau, anh_nt) and x.type not in ('UVMAP',):
            nd.remove(x)
    ra = nd.new('ShaderNodeOutputMaterial'); b = nd.new('ShaderNodeBsdfPrincipled')
    lk.new(b.outputs[0], ra.inputs[0])
    b.inputs['Roughness'].default_value = 0.52
    # rám nắng: giảm sáng, thêm vàng nâu
    hsv = nd.new('ShaderNodeHueSaturation')
    hsv.inputs['Hue'].default_value = 0.515; hsv.inputs['Saturation'].default_value = 1.05; hsv.inputs['Value'].default_value = 0.80
    lk.new(anh_mau.outputs['Color'], hsv.inputs['Color'])
    nhuom = nd.new('ShaderNodeMix'); nhuom.data_type = 'RGBA'; nhuom.blend_type = 'MULTIPLY'
    nhuom.inputs['Factor'].default_value = 1.0
    lk.new(hsv.outputs[0], nhuom.inputs[6]); nhuom.inputs[7].default_value = (0.93, 0.80, 0.66, 1)
    # chiếu mặt nạ chữ thẳng từ phía trước (trục Y) lên mặt ngoài cẳng tay
    tc = nd.new('ShaderNodeTexCoord'); tach = nd.new('ShaderNodeSeparateXYZ'); lk.new(tc.outputs['Object'], tach.inputs[0])
    def phep(op, a_, b_):
        x = nd.new('ShaderNodeMath'); x.operation = op
        for i, v in enumerate((a_, b_)):
            if isinstance(v, (int, float)):
                x.inputs[i].default_value = v
            else:
                lk.new(v, x.inputs[i])
        return x.outputs[0]
    u = phep('ADD', phep('DIVIDE', tach.outputs['X'], RONG_KHOI), 0.5)
    v = phep('ADD', phep('DIVIDE', phep('SUBTRACT', tach.outputs['Z'], Z_CHU), CAO_KHOI), 0.5)
    gop = nd.new('ShaderNodeCombineXYZ'); lk.new(u, gop.inputs[0]); lk.new(v, gop.inputs[1])
    t_mn = nd.new('ShaderNodeTexImage'); t_mn.image = img_mn; t_mn.extension = 'CLIP'; t_mn.interpolation = 'Cubic'
    lk.new(gop.outputs[0], t_mn.inputs[0])
    # chỉ mặt hướng ra trước (pháp tuyến −Y)
    tach_n = nd.new('ShaderNodeSeparateXYZ'); lk.new(tc.outputs['Normal'], tach_n.inputs[0])
    huong = nd.new('ShaderNodeMapRange'); huong.inputs['From Min'].default_value = -0.15; huong.inputs['From Max'].default_value = -0.55
    lk.new(tach_n.outputs['Y'], huong.inputs['Value'])
    he_so = phep('MULTIPLY', phep('MULTIPLY', t_mn.outputs['Color'], huong.outputs[0]), 0.88)
    muc = nd.new('ShaderNodeMix'); muc.data_type = 'RGBA'; muc.blend_type = 'MULTIPLY'
    lk.new(he_so, muc.inputs['Factor']); lk.new(nhuom.outputs[2], muc.inputs[6])
    muc.inputs[7].default_value = (0.10, 0.13, 0.20, 1)                # mực chàm xanh đen dưới da
    lk.new(muc.outputs[2], b.inputs['Base Color'])
    if anh_nt:
        nm = nd.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 1.0
        lk.new(anh_nt.outputs['Color'], nm.inputs['Color']); lk.new(nm.outputs[0], b.inputs['Normal'])
        anh_nt.image.colorspace_settings.name = 'Non-Color'


for m in me.materials:
    vat_lieu_da(m)
for p in me.polygons:
    p.use_smooth = True

# làm mịn bề mặt quét (1 bậc chia nhỏ)
mod = tay.modifiers.new('Min', 'SUBSURF'); mod.levels = 1; mod.render_levels = 1
mod.uv_smooth = 'PRESERVE_BOUNDARIES'
bpy.context.view_layer.objects.active = tay
bpy.ops.object.select_all(action='DESELECT'); tay.select_set(True)
bpy.ops.object.modifier_apply(modifier='Min')


# =====================================================================
# 5. ỐNG TAY ÁO VẢI NÂU XẮN LÊN (che chỗ cắt) + ĐẾ GỖ
# =====================================================================
def vl_vai():
    m = bpy.data.materials.new('VaiNau'); m.use_nodes = True
    nd = m.node_tree.nodes; lk = m.node_tree.links; b = nd['Principled BSDF']
    tc = nd.new('ShaderNodeTexCoord')
    nhieu = nd.new('ShaderNodeTexNoise'); nhieu.inputs['Scale'].default_value = 60; nhieu.inputs['Detail'].default_value = 6
    lk.new(tc.outputs['Object'], nhieu.inputs['Vector'])
    ram = nd.new('ShaderNodeValToRGB')
    ram.color_ramp.elements[0].color = (0.040, 0.020, 0.010, 1); ram.color_ramp.elements[1].color = (0.105, 0.052, 0.024, 1)   # vải nhuộm củ nâu
    lk.new(nhieu.outputs['Fac'], ram.inputs[0]); lk.new(ram.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.95
    # sợi dệt thô: 2 vân sóng chéo nhau làm gồ
    det = []
    for truc_ in ('X', 'Z'):
        w = nd.new('ShaderNodeTexWave'); w.bands_direction = truc_ if truc_ != 'Z' else 'Z'
        w.inputs['Scale'].default_value = 520; w.inputs['Distortion'].default_value = 2.5
        lk.new(tc.outputs['Object'], w.inputs['Vector']); det.append(w)
    cong = nd.new('ShaderNodeMath'); cong.operation = 'ADD'
    lk.new(det[0].outputs['Fac'], cong.inputs[0]); lk.new(det[1].outputs['Fac'], cong.inputs[1])
    bu = nd.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.15; bu.inputs['Distance'].default_value = 0.0008
    lk.new(cong.outputs[0], bu.inputs['Height']); lk.new(bu.outputs[0], b.inputs['Normal'])
    return m


VAI = vl_vai()
CANH, VONG = 64, 22
rng = np.random.default_rng(3)
pha = rng.uniform(0, 2 * math.pi, 4)
SONG = [(int(rng.integers(1, 8)), float(rng.uniform(0.5, 3.5)), float(rng.uniform(0.0015, 0.0045)), float(rng.uniform(0, 6.3))) for _ in range(9)]
d, f = [], []
z0, z1 = CAO_DE, CAO_DE + DINH_AO
for j in range(VONG + 1):
    s = j / VONG
    z = z0 + (z1 - z0) * s
    for k in range(CANH):
        g = 2 * math.pi * k / CANH
        # phình ở giữa (vải xắn cuộn), thu về sát tay ở mép trên; nếp gấp không đều (tổng nhiều sóng ngẫu nhiên)
        r = R_CAT * (1.20 + 0.12 * math.sin(math.pi * min(s * 1.1, 1.0)) - 0.20 * max(0.0, s - 0.82) / 0.18)
        nep = 0.0
        for i_ in range(len(SONG)):
            ka, kz, bien_do, ph = SONG[i_]
            nep += bien_do * math.sin(ka * g + kz * s * 2 * math.pi + ph)
        r += nep * math.sin(math.pi * min(s * 1.05, 1.0)) ** 0.5
        d.append((r * math.cos(g), r * math.sin(g) * 0.88, z))
for j in range(VONG):
    for k in range(CANH):
        f.append((j * CANH + k, j * CANH + (k + 1) % CANH, (j + 1) * CANH + (k + 1) % CANH, (j + 1) * CANH + k))
f.append(tuple(range(CANH - 1, -1, -1)))
# mép trên gập vào trong (độ dày vải)
b0 = len(d)
for k in range(CANH):
    x, y, z = d[VONG * CANH + k]
    d.append((x * 0.93, y * 0.93, z - 0.012))
for k in range(CANH):
    f.append((VONG * CANH + k, b0 + k, b0 + (k + 1) % CANH, VONG * CANH + (k + 1) % CANH))
me_ao = bpy.data.meshes.new('OngTayAo'); me_ao.from_pydata(d, [], f); me_ao.materials.append(VAI)
me_ao.polygons.foreach_set('use_smooth', [True] * len(me_ao.polygons)); me_ao.update()
ao = tao_vat('OngTayAo', me_ao)

GO = vlt.vat_lieu_go('DeGo', mau=(0.16, 0.075, 0.035), toa_do='vat_the', co_van=5.0, nham=0.55)
d, f = [], []
R_DE = 0.115
bien = [(R_DE - 0.004, 0.0), (R_DE, 0.004), (R_DE, CAO_DE - 0.012), (R_DE - 0.006, CAO_DE - 0.004), (R_DE - 0.016, CAO_DE), (0.0, CAO_DE)]
canh_de = 72
for r_, z_ in bien:
    for k in range(canh_de):
        g = 2 * math.pi * k / canh_de
        d.append((r_ * math.cos(g), r_ * math.sin(g), z_))
for i in range(len(bien) - 1):
    for k in range(canh_de):
        f.append((i * canh_de + k, i * canh_de + (k + 1) % canh_de, (i + 1) * canh_de + (k + 1) % canh_de, (i + 1) * canh_de + k))
f.append(tuple(range(canh_de - 1, -1, -1)))
me_de = bpy.data.meshes.new('DeGo'); me_de.from_pydata(d, [], f); me_de.materials.append(GO)
me_de.polygons.foreach_set('use_smooth', [True] * len(me_de.polygons)); me_de.update()
de = tao_vat('DeGo', me_de)
mo = de.modifiers.new('MinCanh', 'EDGE_SPLIT'); mo.split_angle = math.radians(40)

# =====================================================================
# 6. GỘP – NƯỚNG – XUẤT
# =====================================================================
bpy.ops.object.select_all(action='DESELECT')
for o in (tay, ao, de):
    o.select_set(True)
bpy.context.view_layer.objects.active = de
bpy.ops.object.modifier_apply(modifier='MinCanh')
bpy.context.view_layer.objects.active = tay
bpy.ops.object.join()
khoi = bpy.context.view_layer.objects.active
khoi.name = 'CanhTaySatThat'
# giữ lại UV gốc của bản quét để nướng ảnh da cho đúng, rồi trải lưới mới
so_tg = sum(len(p.vertices) - 2 for p in khoi.data.polygons)
print(f'[satthat] {so_tg} tam giác trước khi nướng')
cuoi = vlt.nuong_tai_cho(khoi, kich_thuoc=2048, mau_ao=24, ti_le_ao=0.8, ao_xa=0.05, ten='CanhTaySatThat', nham=False)
cuoi.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.6

bpy.ops.object.select_all(action='DESELECT'); khoi.select_set(True)
bpy.ops.export_scene.gltf(filepath=RA, export_format='GLB', use_selection=True, export_apply=True,
                          export_yup=True, export_image_format='JPEG', export_jpeg_quality=88)
print(f'[satthat] {so_tg} tam giác / đã xuất {RA}')

if ANH:
    try:
        sc.render.engine = 'BLENDER_EEVEE'
    except TypeError:
        sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 900, 1100
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w
    w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.58, 0.62, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
    sun = bpy.data.objects.new('Mat', bpy.data.lights.new('Mat', 'SUN')); sc.collection.objects.link(sun)
    sun.data.energy = 3.5; sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = 70
    cao = max(v.co.z for v in khoi.data.vertices)
    cam.location = (0.25, -1.25, cao * 0.62); cam.rotation_euler = (math.radians(88), 0, math.radians(11))
    sc.render.filepath = ANH
    bpy.ops.render.render(write_still=True)
