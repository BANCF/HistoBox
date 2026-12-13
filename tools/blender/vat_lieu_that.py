# vat_lieu_that.py – Thư viện dùng chung: vật liệu ẢNH THẬT (PBR, CC0 Poly Haven) + "nướng" (bake) ra một bộ ảnh gọn cho glTF.
#
# Vì sao phải nướng: mô hình dùng nhiều vật liệu ảnh 2K lặp lại (gạch, đá, ngói…) sẽ rất nặng cho Raspberry Pi.
# Blender (Cycles) tính sẵn màu + độ khuất sáng (AO) + lồi lõm (normal) + độ nhám của mọi bề mặt rồi in vào
# MỘT bộ ảnh (atlas) theo lưới UV riêng. glTF xuất ra chỉ còn 1 vật liệu, vài ảnh 2048 px, Three.js vẽ nhẹ mà vẫn giống thật.
#
# Cách dùng trong script dựng mô hình:
#   sys.path.insert(0, os.path.dirname(__file__)); import vat_lieu_that as vlt
#   gach = vlt.vat_lieu_pbr('Gach', 'dark_brick_wall', co_m=2.0)       # ảnh lặp lại mỗi 2 m
#   ... gán vật liệu, gộp thành 1 vật thể ...
#   vlt.nuong_va_xuat(vat_the, 'ra.glb', kich_thuoc=2048)

import os
import bpy
import numpy as np

THU_MUC_VAT_LIEU = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                 '..', '..', 'assets', 'models', 'nguon', '_vat-lieu'))


def _anh(duong, mau_du_lieu=False):
    img = bpy.data.images.load(duong, check_existing=True)
    if mau_du_lieu:
        img.colorspace_settings.name = 'Non-Color'
    return img


def vat_lieu_pbr(ten, bo, co_m=2.0, nhuom=(1.0, 1.0, 1.0), do_loi=1.0, nham_them=0.0, bao_hoa=1.0, sang=1.0, toa_do='uv'):
    """Vật liệu PBR từ bộ ảnh _vat-lieu/<bo>/{mau,phap_tuyen,nham,ao}.jpg.
    co_m: bề rộng (mét) mà 1 ô ảnh phủ; nhuom: nhân màu (nhuộm vàng tường vôi…); do_loi: cường độ lồi lõm;
    bao_hoa, sang: chỉnh độ đậm màu và độ sáng (vd. vữa nâu → đá xám: bao_hoa=0.1, sang=1.6).
    toa_do='vat_the': dán ảnh theo tọa độ vật thể, chiếu hộp (cho lưới không có UV như sa bàn, thuyền);
    khi đó lồi lõm lấy từ ảnh AO (chỗ khuất = chỗ lõm) thay cho ảnh pháp tuyến."""
    thu_muc = os.path.join(THU_MUC_VAT_LIEU, bo)
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    nt = m.node_tree; n = nt.nodes; l = nt.links
    bsdf = n['Principled BSDF']
    hop_chieu = toa_do == 'vat_the'
    if hop_chieu:
        tc = n.new('ShaderNodeTexCoord'); nguon = tc.outputs['Object']
    else:
        uv = n.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; nguon = uv.outputs['UV']
    ma = n.new('ShaderNodeMapping'); ma.inputs['Scale'].default_value = (1 / co_m, 1 / co_m, 1 / co_m if hop_chieu else 1)
    l.new(nguon, ma.inputs['Vector'])

    def tex(tep, du_lieu):
        t = n.new('ShaderNodeTexImage'); t.image = _anh(os.path.join(thu_muc, tep), du_lieu)
        if hop_chieu:
            t.projection = 'BOX'; t.projection_blend = 0.3
        l.new(ma.outputs['Vector'], t.inputs['Vector'])
        return t

    mau = tex('mau.jpg', False)
    hsv = n.new('ShaderNodeHueSaturation')
    hsv.inputs['Saturation'].default_value = bao_hoa; hsv.inputs['Value'].default_value = sang
    l.new(mau.outputs['Color'], hsv.inputs['Color'])
    ao = tex('ao.jpg', True)
    nhan = n.new('ShaderNodeMix'); nhan.data_type = 'RGBA'; nhan.blend_type = 'MULTIPLY'
    nhan.inputs['Factor'].default_value = 1.0
    l.new(hsv.outputs['Color'], nhan.inputs['A'])
    nhuom_n = n.new('ShaderNodeMix'); nhuom_n.data_type = 'RGBA'; nhuom_n.blend_type = 'MULTIPLY'
    nhuom_n.inputs['Factor'].default_value = 1.0
    l.new(ao.outputs['Color'], nhuom_n.inputs['A']); nhuom_n.inputs['B'].default_value = (*nhuom, 1)
    l.new(nhuom_n.outputs['Result'], nhan.inputs['B'])
    l.new(nhan.outputs['Result'], bsdf.inputs['Base Color'])
    nham = tex('nham.jpg', True)
    if nham_them:
        cong = n.new('ShaderNodeMath'); cong.operation = 'ADD'; cong.use_clamp = True
        cong.inputs[1].default_value = nham_them
        l.new(nham.outputs['Color'], cong.inputs[0]); l.new(cong.outputs['Value'], bsdf.inputs['Roughness'])
    else:
        l.new(nham.outputs['Color'], bsdf.inputs['Roughness'])
    if hop_chieu:
        bump = n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = min(1.0, 0.35 * do_loi)
        bump.inputs['Distance'].default_value = 0.02 * co_m
        l.new(ao.outputs['Color'], bump.inputs['Height']); l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
        return m
    pt = tex('phap_tuyen.jpg', True)
    nm = n.new('ShaderNodeNormalMap'); nm.uv_map = 'UVMap'; nm.inputs['Strength'].default_value = do_loi
    l.new(pt.outputs['Color'], nm.inputs['Color']); l.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    return m


def vat_lieu_mau(ten, mau, nham=0.8, kim=0.0):
    """Vật liệu màu trơn (chỉ dùng cho chi tiết rất nhỏ hoặc lòng cửa tối)."""
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*mau, 1)
    b.inputs['Roughness'].default_value = nham
    b.inputs['Metallic'].default_value = kim
    return m


def vat_lieu_go(ten, mau=(0.20, 0.10, 0.05), toa_do='uv', co_van=6.0, nham=0.75):
    """Gỗ cũ: vân gỗ thủ tục (sóng + nhiễu) để cửa, cột không bị phẳng màu.
    toa_do='vat_the': vân theo tọa độ vật thể (lưới không có UV); co_van: số vân trên 1 đơn vị."""
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    nt = m.node_tree; n = nt.nodes; l = nt.links
    b = n['Principled BSDF']
    if toa_do == 'vat_the':
        nguon = n.new('ShaderNodeTexCoord').outputs['Object']
    else:
        uv = n.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; nguon = uv.outputs['UV']
    song = n.new('ShaderNodeTexWave'); song.inputs['Scale'].default_value = co_van
    song.inputs['Distortion'].default_value = 6.0; song.inputs['Detail'].default_value = 3.0
    l.new(nguon, song.inputs['Vector'])
    ram = n.new('ShaderNodeValToRGB')
    ram.color_ramp.elements[0].color = (mau[0] * 0.55, mau[1] * 0.55, mau[2] * 0.55, 1)
    ram.color_ramp.elements[1].color = (*mau, 1)
    l.new(song.outputs['Fac'], ram.inputs['Fac']); l.new(ram.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = nham
    bump = n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25
    l.new(song.outputs['Fac'], bump.inputs['Height']); l.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def _anh_nuong(ten, kt, du_lieu):
    img = bpy.data.images.new(ten, kt, kt, alpha=False, float_buffer=False)
    if du_lieu:
        img.colorspace_settings.name = 'Non-Color'
    return img


def nuong_tai_cho(vt, kich_thuoc=2048, mau_ao=24, ti_le_ao=1.0, uv_san=None, an=(), ao_xa=None, ten=None,
                  phap_tuyen=True, nham=True):
    """Nướng màu × AO (+ pháp tuyến, độ nhám) của vật thể vt rồi thay mọi vật liệu của nó bằng 1 vật liệu ảnh.
    uv_san: tên lưới UV có sẵn để nướng vào (vd. địa hình trải phẳng từ trên xuống); None = tự trải lưới 'NuongUV'.
    an: các vật thể tạm ẩn khi nướng (mặt nước, thuyền đang chuyển động…) để không in bóng sai.
    ao_xa: bán kính tìm khuất sáng (đơn vị cảnh); mô hình nhỏ như sa bàn cần đặt nhỏ.
    Trả về vật liệu mới."""
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    ten = ten or vt.name
    if ao_xa is not None:
        if sc.world is None:
            sc.world = bpy.data.worlds.new('TheGioi')
        sc.world.light_settings.distance = ao_xa
    me = vt.data
    uv_ten = uv_san or 'NuongUV'
    if uv_san is None:
        if 'NuongUV' not in me.uv_layers:
            me.uv_layers.new(name='NuongUV')
        me.uv_layers.active = me.uv_layers['NuongUV']
        bpy.ops.object.select_all(action='DESELECT')
        vt.select_set(True); bpy.context.view_layer.objects.active = vt
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.004, area_weight=0.0, scale_to_bounds=True)
        bpy.ops.object.mode_set(mode='OBJECT')
    me.uv_layers.active = me.uv_layers[uv_ten]

    kenh = ['mau', 'ao'] + (['phap_tuyen'] if phap_tuyen else []) + (['nham'] if nham else [])
    anh = {k: _anh_nuong(f'{ten}_{k}', kich_thuoc, k != 'mau') for k in kenh}

    def dat_dich(img):
        for m in me.materials:
            n = m.node_tree.nodes
            t = n.get('DichNuong') or n.new('ShaderNodeTexImage')
            t.name = 'DichNuong'; t.image = img
            n.active = t

    da_an = [o for o in an if not o.hide_render]
    for o in da_an:
        o.hide_render = True
    bpy.ops.object.select_all(action='DESELECT')
    vt.select_set(True); bpy.context.view_layer.objects.active = vt
    bk = sc.render.bake
    bk.margin = 6
    bk.use_selected_to_active = False
    sc.cycles.samples = 4                       # màu, pháp tuyến, độ nhám: chỉ cần khử răng cưa
    dat_dich(anh['mau'])
    bk.use_pass_direct = False; bk.use_pass_indirect = False; bk.use_pass_color = True
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'})
    if phap_tuyen:
        dat_dich(anh['phap_tuyen'])
        bk.normal_space = 'TANGENT'
        bpy.ops.object.bake(type='NORMAL')
    if nham:
        dat_dich(anh['nham'])
        bpy.ops.object.bake(type='ROUGHNESS')
    sc.cycles.samples = mau_ao
    dat_dich(anh['ao'])
    bpy.ops.object.bake(type='AO')
    for o in da_an:
        o.hide_render = False

    # Màu cuối = màu × (AO làm dịu): chỗ khuất tối đi như ảnh chụp thật
    kt = kich_thuoc
    a = np.empty(kt * kt * 4, np.float32); anh['mau'].pixels.foreach_get(a)
    o = np.empty(kt * kt * 4, np.float32); anh['ao'].pixels.foreach_get(o)
    a = a.reshape(-1, 4); o = o.reshape(-1, 4)
    he_so = 1.0 - ti_le_ao * (1.0 - o[:, :1]) * 0.85
    a[:, :3] *= he_so
    anh['mau'].pixels.foreach_set(a.ravel())
    for img in anh.values():
        img.pack()

    # Thay toàn bộ vật liệu bằng 1 vật liệu dùng ảnh đã nướng
    cuoi = bpy.data.materials.new(f'{ten}_Nuong')
    cuoi.use_nodes = True
    n = cuoi.node_tree.nodes; l = cuoi.node_tree.links; b = n['Principled BSDF']
    uv = n.new('ShaderNodeUVMap'); uv.uv_map = uv_ten
    def tex(img):
        t = n.new('ShaderNodeTexImage'); t.image = img; l.new(uv.outputs['UV'], t.inputs['Vector']); return t
    l.new(tex(anh['mau']).outputs['Color'], b.inputs['Base Color'])
    if nham:
        l.new(tex(anh['nham']).outputs['Color'], b.inputs['Roughness'])
    else:
        b.inputs['Roughness'].default_value = 0.85
    if phap_tuyen:
        nm = n.new('ShaderNodeNormalMap'); nm.uv_map = uv_ten
        l.new(tex(anh['phap_tuyen']).outputs['Color'], nm.inputs['Color']); l.new(nm.outputs['Normal'], b.inputs['Normal'])
    me.materials.clear(); me.materials.append(cuoi)
    me.polygons.foreach_set('material_index', [0] * len(me.polygons))
    for lop in [x.name for x in me.uv_layers if x.name != uv_ten]:
        me.uv_layers.remove(me.uv_layers[lop])
    me.uv_layers.active = me.uv_layers[uv_ten]
    me.update()
    return cuoi


def nuong_va_xuat(vt, ra_glb, kich_thuoc=2048, mau_ao=24, ti_le_ao=1.0, xuat_them=None):
    """Nướng màu × AO, normal, độ nhám của vật thể vt vào 1 bộ ảnh rồi xuất glTF (.glb) chỉ còn 1 vật liệu."""
    nuong_tai_cho(vt, kich_thuoc, mau_ao, ti_le_ao, ten='DaNuong')
    bpy.ops.object.select_all(action='DESELECT'); vt.select_set(True)
    for o2 in (xuat_them or []):
        o2.select_set(True)
    bpy.ops.export_scene.gltf(filepath=ra_glb, export_format='GLB', use_selection=True, export_apply=True,
                              export_yup=True, export_image_format='JPEG', export_jpeg_quality=88)
