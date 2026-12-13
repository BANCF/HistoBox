---
description: Thêm khung cho một thẻ mới vào gói thẻ (nội dung do học sinh viết)
---
1. Hỏi thầy Bằng: mã thẻ (`TRAN-NV02`…), loại (NV/SK/DT/DD/TD/TP), tên thẻ, thuộc bộ ba nào. Không tự đặt tên nhân vật, sự kiện.
2. Thêm vào `data/<goi>.json` một khối theo cấu trúc trong `docs/02-dac-ta-he-thong.md`, với `narration`, `quiz`, `hotspots`, `sources` để giá trị `"TODO-HS"`.
3. Nếu thẻ thuộc bộ ba mới, thêm vào `combos` (chỉ ghi mã thẻ, không tự đặt tên bộ ba nếu chưa được cho).
4. Chạy `tools/validate_pack.py --allow-todo` (nếu đã có).
5. Ghi vào `HANDOFF-LOG.md`: thẻ nào đang chờ học sinh viết nội dung.
