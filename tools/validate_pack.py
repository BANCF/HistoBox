#!/usr/bin/env python3
"""
validate_pack.py – Công cụ kiểm tra gói thẻ HistoBox (ví dụ: data/tran.json).

Cách dùng:
    python tools/validate_pack.py data/tran.json
    python tools/validate_pack.py data/tran.json --allow-todo

Chỉ dùng thư viện chuẩn của Python 3 (không cần cài thêm gói ngoài).
Nếu gói thẻ hợp lệ: in 'OK' và thoát mã 0.
Nếu có lỗi: liệt kê từng lỗi bằng tiếng Việt (kèm số dòng và mã thẻ) và thoát mã 1.
"""

import argparse
import json
import math
import re
import sys
from pathlib import Path

# Thư mục gốc kho HistoBox (thư mục cha của tools/), dùng để kiểm tra đường dẫn audio/model
GOC_KHO = Path(__file__).resolve().parent.parent

# Các trường bắt buộc phải có ở mỗi thẻ (theo docs/02-dac-ta-he-thong.md và T02)
TRUONG_BAT_BUOC_THE = (
    "card_id",
    "type",
    "title",
    "placeholder",
    "trust",
    "narration",
    "quiz",
    "sources",
)

# Giá trị hợp lệ cho loại thẻ và độ tin cậy hình ảnh
# NV nhân vật · SK sự kiện · DT di sản/di tích · DD địa danh · TD triều đại · TP tác phẩm
LOAI_THE_HOP_LE = ("NV", "SK", "DT", "DD", "TD", "TP")
MAU_LOAI = "|".join(LOAI_THE_HOP_LE)   # dùng trong biểu thức kiểm tra card_id
TRUST_HOP_LE = ("quet_that", "phuc_dung", "minh_hoa")

# Chuỗi đánh dấu nội dung chờ học sinh điền
DAU_TODO = "TODO-HS"

# Bộ giải mã JSON dùng để dò vị trí từng khóa, từng phần tử trong văn bản gốc
BO_GIAI_MA = json.JSONDecoder()


def so_dong(van_ban, vi_tri):
    """Đổi vị trí ký tự (đếm từ 0) thành số dòng trong file (đếm từ 1)."""
    return van_ban.count("\n", 0, vi_tri) + 1


def bo_khoang_trang(van_ban, i):
    """Bỏ qua dấu cách, tab, ký tự xuống dòng bắt đầu từ vị trí i."""
    do_dai = len(van_ban)
    while i < do_dai and van_ban[i] in " \t\r\n":
        i += 1
    return i


def vi_tri_cac_khoa(van_ban, vi_tri_obj):
    """
    Với một đối tượng JSON {...} bắt đầu ở vi_tri_obj,
    trả về dict: { tên_khóa: (vị_trí_khóa, vị_trí_giá_trị, kết_thúc_giá_trị) }.
    Nhờ đó ta biết chính xác mỗi trường nằm ở dòng nào trong file gốc.
    """
    ket_qua = {}
    i = bo_khoang_trang(van_ban, vi_tri_obj)
    if i >= len(van_ban) or van_ban[i] != "{":
        return ket_qua
    i = bo_khoang_trang(van_ban, i + 1)
    while i < len(van_ban) and van_ban[i] != "}":
        vi_tri_khoa = i
        khoa, i = BO_GIAI_MA.raw_decode(van_ban, i)
        i = bo_khoang_trang(van_ban, i)
        if i < len(van_ban) and van_ban[i] == ":":
            i = bo_khoang_trang(van_ban, i + 1)
        vi_tri_gia_tri = i
        _, ket_thuc = BO_GIAI_MA.raw_decode(van_ban, i)
        ket_qua[khoa] = (vi_tri_khoa, vi_tri_gia_tri, ket_thuc)
        i = bo_khoang_trang(van_ban, ket_thuc)
        if i < len(van_ban) and van_ban[i] == ",":
            i = bo_khoang_trang(van_ban, i + 1)
    return ket_qua


def vi_tri_cac_phan_tu(van_ban, vi_tri_mang):
    """
    Với một mảng JSON [...] bắt đầu ở vi_tri_mang,
    trả về danh sách [(vị_trí_đầu, vị_trí_cuối), ...] của từng phần tử.
    """
    ket_qua = []
    i = bo_khoang_trang(van_ban, vi_tri_mang)
    if i >= len(van_ban) or van_ban[i] != "[":
        return ket_qua
    i = bo_khoang_trang(van_ban, i + 1)
    while i < len(van_ban) and van_ban[i] != "]":
        vi_tri_dau = i
        _, ket_thuc = BO_GIAI_MA.raw_decode(van_ban, i)
        ket_qua.append((vi_tri_dau, ket_thuc))
        i = bo_khoang_trang(van_ban, ket_thuc)
        if i < len(van_ban) and van_ban[i] == ",":
            i = bo_khoang_trang(van_ban, i + 1)
    return ket_qua


def la_chuoi_co_noi_dung(gia_tri):
    """Kiểm tra gia_tri là chuỗi (str) và không bị bỏ trống."""
    return isinstance(gia_tri, str) and gia_tri.strip() != ""


def la_so_nguyen(gia_tri):
    """Kiểm tra gia_tri là số nguyên thật sự (loại trừ True/False vì bool là con của int)."""
    return isinstance(gia_tri, int) and not isinstance(gia_tri, bool)


def la_so(gia_tri):
    """Kiểm tra gia_tri là số nguyên hoặc số thực (loại trừ True/False)."""
    return isinstance(gia_tri, (int, float)) and not isinstance(gia_tri, bool)


def tim_todo(gia_tri, van_ban, vi_tri_dau, duong_dan, ngu_canh, danh_sach_loi):
    """Duyệt đệ quy mọi chuỗi bên trong gia_tri để phát hiện đánh dấu 'TODO-HS'."""
    if isinstance(gia_tri, str):
        if DAU_TODO in gia_tri:
            dong = so_dong(van_ban, vi_tri_dau)
            danh_sach_loi.append(
                f"Dòng {dong} [{ngu_canh}]: Còn đánh dấu '{DAU_TODO}' ở trường '{duong_dan}' "
                f"(dùng --allow-todo nếu đang soạn khung)"
            )
    elif isinstance(gia_tri, list):
        cac_vi_tri = vi_tri_cac_phan_tu(van_ban, vi_tri_dau)
        for chi_so, phan_tu in enumerate(gia_tri):
            vt = cac_vi_tri[chi_so][0] if chi_so < len(cac_vi_tri) else vi_tri_dau
            ten_con = f"{duong_dan}[{chi_so}]" if duong_dan else f"[{chi_so}]"
            tim_todo(phan_tu, van_ban, vt, ten_con, ngu_canh, danh_sach_loi)
    elif isinstance(gia_tri, dict):
        cac_khoa = vi_tri_cac_khoa(van_ban, vi_tri_dau)
        for khoa, con in gia_tri.items():
            vt = cac_khoa[khoa][1] if khoa in cac_khoa else vi_tri_dau
            ten_con = f"{duong_dan}.{khoa}" if duong_dan else khoa
            tim_todo(con, van_ban, vt, ten_con, ngu_canh, danh_sach_loi)


def kiem_tra_duong_dan_tep(card, ten_truong, nhan_tieng_viet, khoa_the, van_ban, dong_the, nhan_the, loi):
    """Kiểm tra đường dẫn file 'audio' hoặc 'model' (nếu có khai báo thì file phải tồn tại)."""
    if ten_truong not in card:
        return
    gia_tri = card[ten_truong]
    dong = so_dong(van_ban, khoa_the[ten_truong][0]) if ten_truong in khoa_the else dong_the

    # Cho phép bỏ trống "" hoặc None khi chưa có file thu âm / mô hình .glb
    if gia_tri is None or gia_tri == "":
        return
    if not isinstance(gia_tri, str):
        loi.append(f"Dòng {dong} [{nhan_the}]: Trường '{ten_truong}' phải là chuỗi đường dẫn")
        return

    duong_dan = gia_tri.strip()
    if not duong_dan:
        return

    # Không dùng đường dẫn mạng (CDN) hoặc đường dẫn tuyệt đối vì hộp Pi chạy không mạng
    if duong_dan.startswith(("http://", "https://")) or Path(duong_dan).is_absolute():
        loi.append(
            f"Dòng {dong} [{nhan_the}]: Đường dẫn {nhan_tieng_viet} '{duong_dan}' "
            f"phải là đường dẫn tương đối từ gốc kho (không dùng link mạng hay đường dẫn tuyệt đối)"
        )
        return

    tep = GOC_KHO / duong_dan
    if not tep.is_file():
        loi.append(
            f"Dòng {dong} [{nhan_the}]: Khai báo {nhan_tieng_viet} '{duong_dan}' "
            f"nhưng không tìm thấy file tại gốc kho"
        )


def kiem_tra_the(card, chi_so, vi_tri_the, van_ban, ma_goi, da_thay_id, cho_phep_todo, loi):
    """Kiểm tra toàn bộ quy tắc cho một thẻ trong mảng 'cards'."""
    dong_mo_the = so_dong(van_ban, vi_tri_the)
    if not isinstance(card, dict):
        loi.append(f"Dòng {dong_mo_the} [thẻ #{chi_so + 1}]: Mỗi thẻ phải là một đối tượng JSON {{...}}")
        return None

    khoa_the = vi_tri_cac_khoa(van_ban, vi_tri_the)

    # Xác định nhãn hiển thị (mã thẻ) và dòng đại diện của thẻ
    card_id_tho = card.get("card_id")
    if la_chuoi_co_noi_dung(card_id_tho):
        nhan_the = card_id_tho.strip()
    else:
        nhan_the = f"thẻ #{chi_so + 1}"

    dong_the = (
        so_dong(van_ban, khoa_the["card_id"][0])
        if "card_id" in khoa_the
        else dong_mo_the
    )

    def dong_cua(ten_khoa):
        return so_dong(van_ban, khoa_the[ten_khoa][0]) if ten_khoa in khoa_the else dong_the

    # 1. Kiểm tra đủ các trường bắt buộc của thẻ
    for truong in TRUONG_BAT_BUOC_THE:
        if truong not in card:
            if truong == "sources":
                loi.append(f"Dòng {dong_the} [{nhan_the}]: Thiếu trường bắt buộc 'sources' (nguồn trích dẫn)")
            else:
                loi.append(f"Dòng {dong_the} [{nhan_the}]: Thiếu trường bắt buộc '{truong}'")

    # Kiểm tra các trường chuỗi bắt buộc không được để trống
    for truong_chuoi in ("card_id", "type", "title", "placeholder", "trust"):
        if truong_chuoi in card and not la_chuoi_co_noi_dung(card[truong_chuoi]):
            loi.append(
                f"Dòng {dong_cua(truong_chuoi)} [{nhan_the}]: "
                f"Trường '{truong_chuoi}' phải là chuỗi không rỗng"
            )

    # 2. Kiểm tra định dạng card_id, trùng lặp và khớp với type
    loai_trong_ma = None
    card_id_hop_le = None
    if "card_id" in card and la_chuoi_co_noi_dung(card["card_id"]):
        cid = card["card_id"]
        card_id_hop_le = cid
        dong_id = dong_cua("card_id")

        if ma_goi:
            mau_id = rf"^{re.escape(ma_goi)}-({MAU_LOAI})\d{{2}}$"
            mau_hien_thi = f"^{ma_goi}-({MAU_LOAI})\\d{{2}}$"
        else:
            mau_id = rf"^[A-Z0-9_]+-({MAU_LOAI})\d{{2}}$"
            mau_hien_thi = f"^<pack>-({MAU_LOAI})\\d{{2}}$"

        khop = re.match(mau_id, cid)
        if not khop:
            loi.append(
                f"Dòng {dong_id} [{nhan_the}]: Mã thẻ '{cid}' sai định dạng "
                f"(phải khớp {mau_hien_thi}, ví dụ: {ma_goi or 'TRAN'}-NV01)"
            )
        else:
            loai_trong_ma = khop.group(1)

        if cid in da_thay_id:
            loi.append(
                f"Dòng {dong_id} [{nhan_the}]: Trùng mã thẻ '{cid}' "
                f"(đã khai báo trước đó ở dòng {da_thay_id[cid]})"
            )
        else:
            da_thay_id[cid] = dong_id

    # Kiểm tra type thuộc LOAI_THE_HOP_LE và khớp phần loại trong card_id
    if "type" in card and la_chuoi_co_noi_dung(card["type"]):
        loai = card["type"]
        dong_type = dong_cua("type")
        if loai not in LOAI_THE_HOP_LE:
            loi.append(
                f"Dòng {dong_type} [{nhan_the}]: Trường 'type' có giá trị '{loai}' không hợp lệ "
                f"(chỉ nhận: {', '.join(LOAI_THE_HOP_LE)})"
            )
        elif loai_trong_ma and loai != loai_trong_ma:
            loi.append(
                f"Dòng {dong_type} [{nhan_the}]: Trường 'type' là '{loai}' "
                f"không khớp với mã thẻ '{card_id_hop_le}' (phải là '{loai_trong_ma}')"
            )

    # 3. Kiểm tra độ tin cậy hình ảnh (trust)
    if "trust" in card and la_chuoi_co_noi_dung(card["trust"]):
        trust = card["trust"]
        if trust not in TRUST_HOP_LE:
            loi.append(
                f"Dòng {dong_cua('trust')} [{nhan_the}]: Trường 'trust' có giá trị '{trust}' không hợp lệ "
                f"(chỉ nhận: {', '.join(TRUST_HOP_LE)})"
            )

    # 4. Kiểm tra đường dẫn file audio, model và các ảnh thẻ tùy chọn (nếu có khai báo)
    kiem_tra_duong_dan_tep(card, "audio", "file âm thanh (audio)", khoa_the, van_ban, dong_the, nhan_the, loi)
    kiem_tra_duong_dan_tep(card, "model", "file mô hình 3D (model)", khoa_the, van_ban, dong_the, nhan_the, loi)
    kiem_tra_duong_dan_tep(card, "art_image", "ảnh khung tranh (art_image)", khoa_the, van_ban, dong_the, nhan_the, loi)
    kiem_tra_duong_dan_tep(card, "card_image", "ảnh thẻ thành phẩm (card_image)", khoa_the, van_ban, dong_the, nhan_the, loi)
    kiem_tra_duong_dan_tep(card, "holo_image", "ảnh chiếu hologram (holo_image)", khoa_the, van_ban, dong_the, nhan_the, loi)
    kiem_tra_duong_dan_tep(card, "holo_video", "video dựng sẵn (holo_video)", khoa_the, van_ban, dong_the, nhan_the, loi)
    kiem_tra_duong_dan_tep(card, "scene_page", "trang sa bàn 3D tương tác (scene_page)", khoa_the, van_ban, dong_the, nhan_the, loi)

    # 4a. Kiểm tra các trường chuỗi tùy chọn phục vụ in thẻ (nếu có phải là chuỗi)
    for truong_in in ("era", "century", "seal", "teaser"):
        if truong_in in card and card[truong_in] is not None and not isinstance(card[truong_in], str):
            loi.append(
                f"Dòng {dong_cua(truong_in)} [{nhan_the}]: Trường '{truong_in}' phải là chuỗi văn bản"
            )

    # 4b. Kiểm tra tỉ lệ hiển thị tùy chọn (holo_scale): nếu có phải là số > 0
    if "holo_scale" in card:
        hs_scale = card["holo_scale"]
        if not la_so(hs_scale) or not math.isfinite(hs_scale) or hs_scale <= 0:
            loi.append(
                f"Dòng {dong_cua('holo_scale')} [{nhan_the}]: Trường 'holo_scale' có giá trị {hs_scale!r} "
                f"không hợp lệ (phải là số > 0)"
            )

    # 4c. Góc nhìn hologram tùy chọn (holo_elev, dùng cho sa bàn): nếu có phải là số từ 0 đến 2
    if "holo_elev" in card:
        hs_elev = card["holo_elev"]
        if not la_so(hs_elev) or not math.isfinite(hs_elev) or not (0 <= hs_elev <= 2):
            loi.append(
                f"Dòng {dong_cua('holo_elev')} [{nhan_the}]: Trường 'holo_elev' có giá trị {hs_elev!r} "
                f"không hợp lệ (phải là số từ 0 đến 2)"
            )

    # 5. Kiểm tra lời thuyết minh (narration)
    so_cau = None
    if "narration" in card:
        nar = card["narration"]
        dong_nar = dong_cua("narration")
        if not isinstance(nar, list):
            loi.append(f"Dòng {dong_nar} [{nhan_the}]: Trường 'narration' phải là một danh sách (mảng)")
        elif len(nar) == 0:
            so_cau = 0
            loi.append(f"Dòng {dong_nar} [{nhan_the}]: Trường 'narration' không được để trống (cần ít nhất 1 câu)")
        else:
            so_cau = len(nar)
            vt_cau = vi_tri_cac_phan_tu(van_ban, khoa_the["narration"][1])
            for j, cau in enumerate(nar):
                dong_cau = so_dong(van_ban, vt_cau[j][0]) if j < len(vt_cau) else dong_nar
                if isinstance(cau, str):
                    if cau.strip() == "":
                        loi.append(f"Dòng {dong_cau} [{nhan_the}]: Câu thuyết minh #{j + 1} không được để trống")
                elif isinstance(cau, dict):
                    if not la_chuoi_co_noi_dung(cau.get("text")):
                        loi.append(
                            f"Dòng {dong_cau} [{nhan_the}]: Câu thuyết minh #{j + 1} thiếu 'text' hoặc bị rỗng"
                        )
                    if "t" in cau and (not la_so(cau["t"]) or cau["t"] < 0):
                        loi.append(
                            f"Dòng {dong_cau} [{nhan_the}]: Câu thuyết minh #{j + 1} có mốc giây 't' không hợp lệ"
                        )
                else:
                    loi.append(
                        f"Dòng {dong_cau} [{nhan_the}]: Câu thuyết minh #{j + 1} "
                        f"phải là chuỗi hoặc đối tượng {{text, t}}"
                    )

    # 6. Kiểm tra điểm nhấn (hotspots) – 'at' phải nằm trong phạm vi số câu thuyết minh
    if "hotspots" in card and card["hotspots"] is not None:
        hs_list = card["hotspots"]
        dong_hs = dong_cua("hotspots")
        if not isinstance(hs_list, list):
            loi.append(f"Dòng {dong_hs} [{nhan_the}]: Trường 'hotspots' phải là một danh sách (mảng)")
        else:
            vt_hs = vi_tri_cac_phan_tu(van_ban, khoa_the["hotspots"][1])
            for j, hs in enumerate(hs_list):
                vt_item = vt_hs[j][0] if j < len(vt_hs) else khoa_the["hotspots"][1]
                dong_item = so_dong(van_ban, vt_item)
                if not isinstance(hs, dict):
                    loi.append(f"Dòng {dong_item} [{nhan_the}]: Điểm nhấn #{j + 1} phải là đối tượng {{label, at}}")
                    continue
                khoa_hs = vi_tri_cac_khoa(van_ban, vt_item)
                if not la_chuoi_co_noi_dung(hs.get("label")):
                    dong_lb = so_dong(van_ban, khoa_hs["label"][0]) if "label" in khoa_hs else dong_item
                    loi.append(f"Dòng {dong_lb} [{nhan_the}]: Điểm nhấn #{j + 1} thiếu 'label' hoặc bị rỗng")
                if "at" not in hs:
                    loi.append(f"Dòng {dong_item} [{nhan_the}]: Điểm nhấn #{j + 1} thiếu trường 'at'")
                else:
                    dong_at = so_dong(van_ban, khoa_hs["at"][0]) if "at" in khoa_hs else dong_item
                    at_val = hs["at"]
                    if not la_so_nguyen(at_val):
                        loi.append(
                            f"Dòng {dong_at} [{nhan_the}]: Điểm nhấn #{j + 1} có 'at' = {at_val!r} "
                            f"không phải là số nguyên"
                        )
                    elif so_cau is not None:
                        if so_cau == 0 or at_val < 0 or at_val >= so_cau:
                            pham_vi = f"0 đến {so_cau - 1}" if so_cau > 0 else "không có câu nào"
                            loi.append(
                                f"Dòng {dong_at} [{nhan_the}]: Điểm nhấn #{j + 1} có 'at' = {at_val} "
                                f"vượt quá số câu thuyết minh (hiện có {so_cau} câu, hợp lệ: {pham_vi})"
                            )

    # 7. Kiểm tra câu hỏi trắc nghiệm (quiz)
    if "quiz" in card:
        quiz = card["quiz"]
        dong_quiz = dong_cua("quiz")
        if not isinstance(quiz, list):
            loi.append(f"Dòng {dong_quiz} [{nhan_the}]: Trường 'quiz' phải là một danh sách (mảng)")
        elif len(quiz) == 0:
            loi.append(f"Dòng {dong_quiz} [{nhan_the}]: Trường 'quiz' không được để trống (cần ít nhất 1 câu hỏi)")
        else:
            vt_quiz = vi_tri_cac_phan_tu(van_ban, khoa_the["quiz"][1])
            for j, cau_hoi in enumerate(quiz):
                vt_ch = vt_quiz[j][0] if j < len(vt_quiz) else khoa_the["quiz"][1]
                dong_ch = so_dong(van_ban, vt_ch)
                if not isinstance(cau_hoi, dict):
                    loi.append(f"Dòng {dong_ch} [{nhan_the}]: Câu hỏi #{j + 1} phải là đối tượng {{q, options, answer}}")
                    continue
                khoa_ch = vi_tri_cac_khoa(van_ban, vt_ch)

                # Nội dung câu hỏi
                if not la_chuoi_co_noi_dung(cau_hoi.get("q")):
                    dong_q = so_dong(van_ban, khoa_ch["q"][0]) if "q" in khoa_ch else dong_ch
                    loi.append(f"Dòng {dong_q} [{nhan_the}]: Câu hỏi #{j + 1} thiếu nội dung 'q' hoặc bị rỗng")

                # Danh sách 3 đáp án A, B, C
                if "options" not in cau_hoi:
                    loi.append(f"Dòng {dong_ch} [{nhan_the}]: Câu hỏi #{j + 1} thiếu trường 'options'")
                else:
                    opts = cau_hoi["options"]
                    dong_opts = so_dong(van_ban, khoa_ch["options"][0]) if "options" in khoa_ch else dong_ch
                    if not isinstance(opts, list):
                        loi.append(f"Dòng {dong_opts} [{nhan_the}]: Câu hỏi #{j + 1} có 'options' không phải danh sách")
                    elif len(opts) != 3:
                        loi.append(
                            f"Dòng {dong_opts} [{nhan_the}]: Câu hỏi #{j + 1} phải có đúng 3 đáp án A, B, C "
                            f"(hiện có {len(opts)})"
                        )
                    else:
                        vt_opts = vi_tri_cac_phan_tu(van_ban, khoa_ch["options"][1])
                        for k, dap_an in enumerate(opts):
                            if not la_chuoi_co_noi_dung(dap_an):
                                dong_opt = so_dong(van_ban, vt_opts[k][0]) if k < len(vt_opts) else dong_opts
                                loi.append(
                                    f"Dòng {dong_opt} [{nhan_the}]: Câu hỏi #{j + 1}, "
                                    f"đáp án {'ABC'[k]} không được để trống"
                                )

                # Đáp án đúng (0, 1 hoặc 2)
                if "answer" not in cau_hoi:
                    loi.append(f"Dòng {dong_ch} [{nhan_the}]: Câu hỏi #{j + 1} thiếu trường 'answer'")
                else:
                    ans = cau_hoi["answer"]
                    dong_ans = so_dong(van_ban, khoa_ch["answer"][0]) if "answer" in khoa_ch else dong_ch
                    if not la_so_nguyen(ans) or ans < 0 or ans > 2:
                        loi.append(
                            f"Dòng {dong_ans} [{nhan_the}]: Câu hỏi #{j + 1} có 'answer' = {ans!r} "
                            f"nằm ngoài phạm vi 0–2"
                        )

    # 8. Kiểm tra nguồn trích dẫn (sources)
    if "sources" in card:
        sources = card["sources"]
        dong_src = dong_cua("sources")
        if not isinstance(sources, list):
            loi.append(f"Dòng {dong_src} [{nhan_the}]: Trường 'sources' phải là một danh sách (mảng)")
        elif len(sources) == 0:
            loi.append(f"Dòng {dong_src} [{nhan_the}]: Thiếu nguồn trích dẫn ('sources' không được để trống)")
        else:
            vt_src = vi_tri_cac_phan_tu(van_ban, khoa_the["sources"][1])
            for j, nguon in enumerate(sources):
                if not la_chuoi_co_noi_dung(nguon):
                    dong_n = so_dong(van_ban, vt_src[j][0]) if j < len(vt_src) else dong_src
                    loi.append(
                        f"Dòng {dong_n} [{nhan_the}]: Nguồn trích dẫn #{j + 1} trong 'sources' không được để trống"
                    )

    # 9. Kiểm tra còn dấu 'TODO-HS' trong thẻ (trừ khi bật --allow-todo)
    if not cho_phep_todo:
        tim_todo(card, van_ban, vi_tri_the, "", nhan_the, loi)

    return card_id_hop_le


def kiem_tra_bo_ba(combos, vi_tri_mang_combos, van_ban, tap_ma_the, cho_phep_todo, loi):
    """Kiểm tra mảng 'combos' (Bộ ba lịch sử): các mã thẻ phải tồn tại trong gói."""
    dong_combos = so_dong(van_ban, vi_tri_mang_combos)
    if not isinstance(combos, list):
        loi.append(f"Dòng {dong_combos} [combos]: Trường 'combos' phải là một danh sách (mảng)")
        return

    vt_combos = vi_tri_cac_phan_tu(van_ban, vi_tri_mang_combos)
    for i, combo in enumerate(combos):
        vt_item = vt_combos[i][0] if i < len(vt_combos) else vi_tri_mang_combos
        dong_item = so_dong(van_ban, vt_item)
        if not isinstance(combo, dict):
            loi.append(f"Dòng {dong_item} [Bộ ba #{i + 1}]: Mỗi bộ ba phải là một đối tượng JSON {{...}}")
            continue

        ten_bo_ba = f"Bộ ba {combo['id']}" if la_chuoi_co_noi_dung(combo.get("id")) else f"Bộ ba #{i + 1}"
        khoa_combo = vi_tri_cac_khoa(van_ban, vt_item)

        if "cards" not in combo:
            loi.append(f"Dòng {dong_item} [{ten_bo_ba}]: Thiếu danh sách 'cards'")
        else:
            ds_the = combo["cards"]
            dong_ds = so_dong(van_ban, khoa_combo["cards"][0]) if "cards" in khoa_combo else dong_item
            if not isinstance(ds_the, list) or len(ds_the) == 0:
                loi.append(f"Dòng {dong_ds} [{ten_bo_ba}]: Trường 'cards' phải là danh sách không rỗng")
            else:
                vt_ds = vi_tri_cac_phan_tu(van_ban, khoa_combo["cards"][1])
                da_dung = set()
                for j, cid in enumerate(ds_the):
                    dong_cid = so_dong(van_ban, vt_ds[j][0]) if j < len(vt_ds) else dong_ds
                    if not la_chuoi_co_noi_dung(cid):
                        loi.append(f"Dòng {dong_cid} [{ten_bo_ba}]: Mã thẻ #{j + 1} trong bộ ba không hợp lệ")
                        continue
                    if cid not in tap_ma_the:
                        loi.append(
                            f"Dòng {dong_cid} [{ten_bo_ba}]: Trỏ tới mã thẻ không tồn tại '{cid}'"
                        )
                    if cid in da_dung:
                        loi.append(
                            f"Dòng {dong_cid} [{ten_bo_ba}]: Lặp lại mã thẻ '{cid}' trong cùng một bộ ba"
                        )
                    da_dung.add(cid)

                if len(ds_the) != 3:
                    loi.append(
                        f"Dòng {dong_ds} [{ten_bo_ba}]: Bộ ba lịch sử cần đúng 3 thẻ (hiện có {len(ds_the)})"
                    )

        if not cho_phep_todo:
            tim_todo(combo, van_ban, vt_item, "", ten_bo_ba, loi)


def kiem_tra_goi_the(duong_dan_json, cho_phep_todo=False):
    """Đọc và kiểm tra toàn bộ một file gói thẻ JSON. Trả về danh sách thông báo lỗi."""
    tep = Path(duong_dan_json)
    if not tep.is_file():
        return [f"Không tìm thấy file gói thẻ: {duong_dan_json}"]

    try:
        # Dùng utf-8-sig để tránh lỗi nếu file trên Windows có ký tự BOM ở đầu
        van_ban = tep.read_text(encoding="utf-8-sig")
    except OSError as e:
        return [f"Không đọc được file '{duong_dan_json}': {e}"]

    try:
        du_lieu = json.loads(van_ban)
    except json.JSONDecodeError as e:
        return [f"Dòng {e.lineno}, cột {e.colno}: File JSON sai cú pháp ({e.msg})"]

    if not isinstance(du_lieu, dict):
        return ["Dòng 1 [gói thẻ]: Nội dung gốc của file JSON phải là một đối tượng {...}"]

    loi = []
    vi_tri_goc = bo_khoang_trang(van_ban, 0)
    khoa_goc = vi_tri_cac_khoa(van_ban, vi_tri_goc)

    # Kiểm tra các trường đầu gói thẻ
    ma_goi = None
    if "pack" not in du_lieu or not la_chuoi_co_noi_dung(du_lieu["pack"]):
        dong_pack = so_dong(van_ban, khoa_goc["pack"][0]) if "pack" in khoa_goc else 1
        loi.append(f"Dòng {dong_pack} [gói thẻ]: Thiếu mã gói thẻ 'pack' (ví dụ: \"TRAN\")")
    else:
        ma_goi = du_lieu["pack"].strip()

    if "title" not in du_lieu or not la_chuoi_co_noi_dung(du_lieu["title"]):
        dong_title = so_dong(van_ban, khoa_goc["title"][0]) if "title" in khoa_goc else 1
        loi.append(f"Dòng {dong_title} [gói thẻ]: Thiếu tên gói thẻ 'title'")

    # Kiểm tra TODO-HS ở các trường cấp đầu (trừ cards và combos sẽ kiểm tra riêng kèm ngữ cảnh)
    if not cho_phep_todo:
        for khoa, gia_tri in du_lieu.items():
            if khoa in ("cards", "combos"):
                continue
            vt = khoa_goc[khoa][1] if khoa in khoa_goc else vi_tri_goc
            tim_todo(gia_tri, van_ban, vt, khoa, "gói thẻ", loi)

    # Kiểm tra danh sách thẻ 'cards'
    tap_ma_the = set()
    if "cards" not in du_lieu:
        loi.append("Dòng 1 [gói thẻ]: Thiếu danh sách thẻ 'cards'")
    else:
        ds_the = du_lieu["cards"]
        dong_cards = so_dong(van_ban, khoa_goc["cards"][0]) if "cards" in khoa_goc else 1
        if not isinstance(ds_the, list):
            loi.append(f"Dòng {dong_cards} [gói thẻ]: Trường 'cards' phải là một danh sách (mảng)")
        elif len(ds_the) == 0:
            loi.append(f"Dòng {dong_cards} [gói thẻ]: Danh sách 'cards' không được để trống")
        else:
            vt_the = vi_tri_cac_phan_tu(van_ban, khoa_goc["cards"][1])
            da_thay_id = {}
            for i, card in enumerate(ds_the):
                vt = vt_the[i][0] if i < len(vt_the) else khoa_goc["cards"][1]
                cid = kiem_tra_the(card, i, vt, van_ban, ma_goi, da_thay_id, cho_phep_todo, loi)
                if cid:
                    tap_ma_the.add(cid)

    # Kiểm tra danh sách bộ ba 'combos' (nếu có)
    if "combos" in du_lieu and du_lieu["combos"] is not None:
        kiem_tra_bo_ba(
            du_lieu["combos"],
            khoa_goc["combos"][1],
            van_ban,
            tap_ma_the,
            cho_phep_todo,
            loi,
        )

    return loi


def main(argv=None):
    # Bảo đảm in tiếng Việt không bị lỗi mã hóa trên cửa sổ lệnh Windows
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    bo_phan_tich = argparse.ArgumentParser(
        description="Kiểm tra tính hợp lệ của file gói thẻ HistoBox (JSON)."
    )
    bo_phan_tich.add_argument(
        "file",
        help="Đường dẫn tới file gói thẻ JSON (ví dụ: data/tran.json)",
    )
    bo_phan_tich.add_argument(
        "--allow-todo",
        action="store_true",
        help="Cho phép còn đánh dấu 'TODO-HS' trong nội dung (dùng khi đang tạo khung thẻ)",
    )
    tham_so = bo_phan_tich.parse_args(argv)

    loi = kiem_tra_goi_the(tham_so.file, cho_phep_todo=tham_so.allow_todo)
    if not loi:
        print("OK")
        return 0

    print(f"Phát hiện {len(loi)} lỗi trong {tham_so.file}:")
    for dong_loi in loi:
        print(f"- {dong_loi}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
