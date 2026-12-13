# trong_dong_that.py – Tô lại mô hình Trống đồng Đông Sơn cho giống hiện vật đồng thau thật (đồng sẫm, gỉ xanh)
#
# Chạy:  blender -b -P tools/blender/trong_dong_that.py -- <trong-dong-dong-son-goc.glb> <ra.glb> [anh_xem_truoc.png]
#
# Mô hình gốc: "Trống đồng Đông Sơn - Việt Nam" – ndnguyen3d (Sketchfab, CC BY 4.0). Giữ nguyên hình khối,
# hoa văn và ảnh pháp tuyến của tác giả. Chỉ thay màu: bản gốc là nền xanh đen + hoa văn vàng (kiểu đồ lưu niệm),
# bản này đổi sang màu đồng thật: nét nổi sáng do mòn, rãnh và nền sẫm có gỉ đồng xanh loang (theo ảnh hiện vật
# trống Ngọc Lũ, Hoàng Hạ ở Bảo tàng Lịch sử quốc gia – chỉ dùng ảnh để so màu).

import math
import sys

import bpy
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:]
VAO, RA = argv[0], argv[1]
ANH = argv[2] if len(argv) > 2 else None

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=VAO)
sc = bpy.context.scene
m = bpy.data.materials['Scene_-_Root']
nd = m.node_tree.nodes


def anh_noi(socket_ten, loai):
    for x in nd:
        if x.type == 'TEX_IMAGE' and x.image:
            for l in x.outputs[0].links:
                if l.to_node.type == loai and (socket_ten is None or l.to_socket.name == socket_ten):
                    return x.image
    raise RuntimeError(loai)


img_mau = anh_noi('Base Color', 'BSDF_PRINCIPLED')
img_orm = anh_noi(None, 'SEPARATE_COLOR')
W, H = img_mau.size
print(f'[trong] ảnh {W}x{H}')


def doc(img):
    a = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(a)
    return a.reshape(H, W, 4)


MAU = doc(img_mau)
ORM = doc(img_orm)
rng = np.random.default_rng(1288)


def nhieu(o, mu=1.0):
    """Nhiễu mịn nhiều tầng (giá trị 0..1) trên lưới UV, ô to o điểm ảnh."""
    tong = np.zeros((H, W), np.float32); tr = 0.0; bien = 1.0
    c = o
    while c >= 4:
        g = rng.random((H // c + 2, W // c + 2)).astype(np.float32)
        y = np.arange(H) / c; x = np.arange(W) / c
        y0 = y.astype(int); x0 = x.astype(int); fy = (y - y0)[:, None]; fx = (x - x0)[None, :]
        fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
        a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; cc = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
        tong += bien * (a * (1 - fx) * (1 - fy) + b * fx * (1 - fy) + cc * (1 - fx) * fy + d * fx * fy)
        tr += bien; bien *= 0.55; c //= 2
    return np.clip(((tong / tr) - 0.5) * mu + 0.5, 0, 1)


def mo(a, r):
    """Làm mờ hộp nhanh (tích lũy) bán kính r."""
    for truc in (0, 1):
        c = np.cumsum(np.pad(a, [(r + 1, r) if i == truc else (0, 0) for i in range(2)], mode='edge'), axis=truc)
        a = (np.take(c, range(2 * r + 1, c.shape[truc]), axis=truc) - np.take(c, range(0, c.shape[truc] - 2 * r - 1), axis=truc)) / (2 * r + 1)
    return a


def tron(a, b, t):
    return a * (1 - t[..., None]) + b * t[..., None]


# mặt nạ hoa văn nổi: vàng (sáng) = nét nổi, xanh đen = nền/rãnh
do_sang = MAU[..., :3] @ np.array([0.30, 0.59, 0.11], np.float32)
noi = np.clip((do_sang - 0.25) / 0.35, 0, 1)
# vùng trơn rộng (chân trống, mặt trơn): không phải nét hoa văn
tron_rong = np.clip((mo(noi, 24) - 0.82) / 0.15, 0, 1)
net = noi * (1 - tron_rong)

n_to = nhieu(256, 1.6)          # mảng gỉ lớn
n_vua = nhieu(64, 1.4)
n_min = nhieu(8, 1.2)           # hạt bề mặt
# lượng gỉ xanh: nhiều ở rãnh/nền, có loang thành mảng; ít trên nét nổi (bị mòn bóng)
gi = np.clip((n_to * 0.65 + n_vua * 0.35) * 1.5 - 0.45, 0, 1)
gi = gi * (0.95 * (1 - net) + 0.18 * net)
gi = np.clip(gi + 0.25 * (1 - noi) * (n_min - 0.5), 0, 1)

# màu (giá trị sRGB như ảnh)
dong_sang = tron(np.array([0.44, 0.33, 0.20], np.float32), np.array([0.62, 0.48, 0.29], np.float32), n_min * 0.6 + n_vua * 0.4)
dong_sam = tron(np.array([0.16, 0.12, 0.08], np.float32), np.array([0.27, 0.20, 0.12], np.float32), n_vua * 0.7 + n_min * 0.3)
xanh_gi = tron(np.array([0.24, 0.34, 0.27], np.float32), np.array([0.40, 0.52, 0.42], np.float32), n_min * 0.5 + n_to * 0.5)
nau_gi = np.array([0.30, 0.22, 0.14], np.float32)

goc = tron(dong_sam, dong_sang, net * (0.75 + 0.25 * n_min))
goc = tron(goc, tron(dong_sam, nau_gi, n_vua), tron_rong * 0.55)            # mảng trơn: đồng xỉn
mau_moi = tron(goc, xanh_gi, gi * 0.85)
mau_moi *= (0.88 + 0.24 * n_min)[..., None]
MAU[..., :3] = np.clip(mau_moi, 0, 1)
MAU[..., 3] = 1.0

# ORM: R = khuất sáng (giữ), G = độ nhám, B = kim loại
nham = 0.40 * net + 0.72 * (1 - net)
nham = nham * (1 - gi) + 0.92 * gi
kim = (0.85 * net + 0.55 * (1 - net)) * (1 - gi * 0.95)
ORM[..., 1] = np.clip(nham + 0.08 * (n_min - 0.5), 0, 1)
ORM[..., 2] = np.clip(kim, 0, 1)

img_mau.pixels.foreach_set(MAU.ravel()); img_mau.update()
img_orm.pixels.foreach_set(ORM.ravel()); img_orm.update()
for img in (img_mau, img_orm):
    img.file_format = 'PNG'
    img.pack()
print(f'[trong] tỉ lệ nét nổi {float(net.mean()):.2f}, gỉ trung bình {float(gi.mean()):.2f}')

bpy.ops.export_scene.gltf(filepath=RA, export_format='GLB', export_yup=True,
                          export_image_format='JPEG', export_jpeg_quality=90)
print(f'[trong] đã xuất {RA}')

if ANH:
    try:
        sc.render.engine = 'BLENDER_EEVEE'
    except TypeError:
        sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1200, 900
    w = bpy.data.worlds.new('w'); sc.world = w
    w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.57, 0.60, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.8
    sun = bpy.data.objects.new('Mat', bpy.data.lights.new('Mat', 'SUN')); sc.collection.objects.link(sun)
    sun.data.energy = 3.0; sun.rotation_euler = (math.radians(45), 0, math.radians(-35))
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = 50
    from mathutils import Vector
    pts = [o.matrix_world @ Vector(c) for o in sc.objects if o.type == 'MESH' for c in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    tam = (mn + mx) / 2; r = (mx - mn).length / 2
    print(f'[trong] khung {tuple(round(v, 2) for v in mn)} → {tuple(round(v, 2) for v in mx)}')
    cam.location = tam + Vector((0.55, -1.6, 1.05)) * r * 1.55
    cam.rotation_euler = (tam - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = ANH
    bpy.ops.render.render(write_still=True)
