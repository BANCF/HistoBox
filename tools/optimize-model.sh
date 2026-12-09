#!/usr/bin/env bash
# optimize-model.sh – Tối ưu mô hình 3D (.glb) cho HistoBox (chạy trên Git Bash Windows & bash Linux/Pi)
#
# Cách dùng:
#   ./tools/optimize-model.sh <vao.glb> <ra.glb> [so_tam_giac_toi_da] [canh_anh_toi_da]
# Ví dụ:
#   ./tools/optimize-model.sh coc-bach-dang-goc.glb assets/models/TRAN-SK01.glb
#   ./tools/optimize-model.sh coc-bach-dang-goc.glb assets/models/TRAN-SK01.glb 35000
#   ./tools/optimize-model.sh coc-bach-dang-goc.glb assets/models/TRAN-SK01.glb 45000 512
#
# Các bước thực hiện (dùng @gltf-transform/cli phiên bản ghim cố định, KHÔNG dùng Draco):
#   1. dedup    – gộp dữ liệu trùng lặp (vật liệu, ảnh, bộ đệm)
#   2. weld     – hàn các đỉnh trùng nhau để bước giảm lưới giữ dáng đẹp hơn
#   3. simplify – giảm số tam giác về dưới ngưỡng mục tiêu (mặc định 45.000)
#   4. resize   – thu nhỏ ảnh bề mặt (texture) tối đa theo cạnh ảnh tối đa (mặc định 1024 px)
#   5. webp     – nén ảnh bề mặt sang WebP (chất lượng 80) để giảm mạnh dung lượng file
#   6. meshopt  – nén hình học bằng Meshopt (giải nén nhanh trên Pi 4 với meshopt_decoder.module.js)

set -euo pipefail

# Phiên bản @gltf-transform/cli được ghim cố định để kết quả ổn định giữa các máy
GLTF_TRANSFORM_VERSION="4.5.1"
GLTF_TRANSFORM_PKG="@gltf-transform/cli@${GLTF_TRANSFORM_VERSION}"

# Ngưỡng cảnh báo theo đặc tả HistoBox (docs/02-dac-ta-he-thong.md)
WARN_MAX_BYTES=2097152   # 2 MB (2 * 1024 * 1024 byte)
WARN_MAX_TRIS=50000      # 50.000 tam giác
WEBP_QUALITY=80          # Chất lượng nén ảnh bề mặt WebP (thang 1–100)

# --- Kiểm tra tham số đầu vào ---
if [ "$#" -lt 2 ] || [ "$#" -gt 4 ]; then
  echo "Cách dùng: $0 <vao.glb> <ra.glb> [so_tam_giac_toi_da, mac dinh 45000] [canh_anh_toi_da, mac dinh 1024]" >&2
  exit 1
fi

INPUT_FILE="$1"
OUTPUT_FILE="$2"
MAX_TRIS="${3:-45000}"
MAX_TEX_SIZE="${4:-1024}"

if [ ! -f "$INPUT_FILE" ]; then
  echo "Lỗi: Không tìm thấy file đầu vào: $INPUT_FILE" >&2
  exit 1
fi

if ! [[ "$MAX_TRIS" =~ ^[1-9][0-9]*$ ]]; then
  echo "Lỗi: so_tam_giac_toi_da phải là số nguyên dương (nhận được: $MAX_TRIS)" >&2
  exit 1
fi

if ! [[ "$MAX_TEX_SIZE" =~ ^[1-9][0-9]*$ ]]; then
  echo "Lỗi: canh_anh_toi_da phải là số nguyên dương (nhận được: $MAX_TEX_SIZE)" >&2
  exit 1
fi

# Kiểm tra đã cài Node.js và npx chưa
if ! command -v node >/dev/null 2>&1 || ! command -v npx >/dev/null 2>&1; then
  echo "Lỗi: Cần cài Node.js (gồm lệnh node và npx) để chạy @gltf-transform/cli." >&2
  exit 1
fi

# Tạo thư mục cha của file đầu ra nếu chưa có
OUT_DIR="$(dirname "$OUTPUT_FILE")"
mkdir -p "$OUT_DIR"

# --- Các hàm phụ trợ dùng Node.js (chạy giống nhau trên Windows Git Bash và Linux/Pi) ---

# Đếm tổng số tam giác của file .glb / .gltf từ phần JSON tiêu đề (nhanh, hoạt động cả sau khi nén Meshopt)
count_tris() {
  node -e '
    const fs = require("fs");
    const buf = fs.readFileSync(process.argv[1]);
    let gltf;
    if (buf.length >= 20 && buf.toString("ascii", 0, 4) === "glTF") {
      const jsonLen = buf.readUInt32LE(12);
      const jsonType = buf.readUInt32LE(16);
      if (jsonType !== 0x4E4F534A) {
        throw new Error("Không tìm thấy khối JSON trong file GLB");
      }
      gltf = JSON.parse(buf.slice(20, 20 + jsonLen).toString("utf8"));
    } else {
      gltf = JSON.parse(buf.toString("utf8"));
    }
    const meshes = gltf.meshes || [];
    const accessors = gltf.accessors || [];
    const meshTris = (meshIdx) => {
      const mesh = meshes[meshIdx];
      if (!mesh) return 0;
      let sum = 0;
      for (const p of (mesh.primitives || [])) {
        const mode = p.mode === undefined ? 4 : p.mode;
        const accIdx = p.indices !== undefined ? p.indices : (p.attributes && p.attributes.POSITION);
        const count = (accIdx !== undefined && accessors[accIdx]) ? accessors[accIdx].count : 0;
        if (mode === 4) sum += Math.floor(count / 3);
        else if (mode === 5 || mode === 6) sum += Math.max(0, count - 2);
      }
      return sum;
    };
    const nodes = (gltf.nodes || []).filter(n => typeof n.mesh === "number");
    let total = 0;
    if (nodes.length > 0) {
      for (const n of nodes) total += meshTris(n.mesh);
    } else {
      for (let i = 0; i < meshes.length; i++) total += meshTris(i);
    }
    console.log(total);
  ' "$1"
}

# Lấy dung lượng file (byte)
file_size_bytes() {
  node -e 'const fs = require("fs"); console.log(fs.statSync(process.argv[1]).size);' "$1"
}

# Định dạng dung lượng byte sang MB (2 chữ số thập phân)
format_mb() {
  node -e 'console.log((Number(process.argv[1]) / (1024 * 1024)).toFixed(2));' "$1"
}

# Tính tỉ lệ giữ lại cho bước simplify (kẹp trong [0.001, 0.99])
calc_ratio() {
  node -e '
    const target = Number(process.argv[1]);
    const current = Number(process.argv[2]);
    const factor = Number(process.argv[3] || 1);
    const r = Math.min(0.99, Math.max(0.001, (target / Math.max(1, current)) * factor));
    console.log(r.toFixed(6));
  ' "$1" "$2" "${3:-1}"
}

# Gọi gltf-transform qua npx với phiên bản ghim cố định
run_gt() {
  npx -y "$GLTF_TRANSFORM_PKG" "$@"
}

# Tạo thư mục tạm và tự xóa khi kết thúc (dù thành công hay lỗi)
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

STEP_DEDUP="$TMP_DIR/1-dedup.glb"
STEP_WELD="$TMP_DIR/2-weld.glb"
STEP_SIMPLIFY="$TMP_DIR/3-simplify.glb"
STEP_RESIZE="$TMP_DIR/4-resize.glb"
STEP_WEBP="$TMP_DIR/5-webp.glb"

IN_BYTES="$(file_size_bytes "$INPUT_FILE")"
IN_MB="$(format_mb "$IN_BYTES")"
IN_TRIS="$(count_tris "$INPUT_FILE")"

echo "=== Tối ưu mô hình 3D HistoBox (${GLTF_TRANSFORM_PKG}) ==="
echo "Đầu vào  : $INPUT_FILE"
echo "Ban đầu  : ${IN_TRIS} tam giác | ${IN_MB} MB (${IN_BYTES} byte)"
echo "Mục tiêu : <= ${MAX_TRIS} tam giác | ảnh <= ${MAX_TEX_SIZE} px (WebP q=${WEBP_QUALITY}) | nén Meshopt"
echo ""

# Bước 1: Gộp dữ liệu trùng lặp
echo "[1/6] Gộp dữ liệu trùng lặp (dedup)..."
run_gt dedup "$INPUT_FILE" "$STEP_DEDUP"

# Bước 2: Hàn các đỉnh trùng vị trí
echo "[2/6] Hàn đỉnh trùng nhau (weld)..."
run_gt weld "$STEP_DEDUP" "$STEP_WELD"

# Bước 3: Giảm số tam giác nếu vượt ngưỡng
CUR_TRIS="$(count_tris "$STEP_WELD")"
if [ "$CUR_TRIS" -gt "$MAX_TRIS" ]; then
  RATIO="$(calc_ratio "$MAX_TRIS" "$CUR_TRIS" 0.96)"
  echo "[3/6] Giảm lưới (simplify): ${CUR_TRIS} -> mục tiêu <= ${MAX_TRIS} tam giác (ratio=${RATIO}, error=0.01)..."
  run_gt simplify "$STEP_WELD" "$STEP_SIMPLIFY" --ratio "$RATIO" --error 0.01

  AFTER_TRIS="$(count_tris "$STEP_SIMPLIFY")"
  # Nếu ngưỡng sai số 0.01 giữ lại nhiều tam giác hơn mục tiêu, nới sai số để đạt ngưỡng
  if [ "$AFTER_TRIS" -gt "$MAX_TRIS" ]; then
    echo "      Còn ${AFTER_TRIS} tam giác (> ${MAX_TRIS}), thử lại với error=0.1..."
    run_gt simplify "$STEP_WELD" "$STEP_SIMPLIFY" --ratio "$RATIO" --error 0.1
    AFTER_TRIS="$(count_tris "$STEP_SIMPLIFY")"
  fi
  if [ "$AFTER_TRIS" -gt "$MAX_TRIS" ]; then
    RATIO_TIGHT="$(calc_ratio "$MAX_TRIS" "$CUR_TRIS" 0.92)"
    echo "      Còn ${AFTER_TRIS} tam giác (> ${MAX_TRIS}), thử lại với error=1 (ratio=${RATIO_TIGHT})..."
    run_gt simplify "$STEP_WELD" "$STEP_SIMPLIFY" --ratio "$RATIO_TIGHT" --error 1
  fi
else
  echo "[3/6] Bỏ qua giảm lưới (hiện có ${CUR_TRIS} tam giác <= ${MAX_TRIS})."
  cp "$STEP_WELD" "$STEP_SIMPLIFY"
fi

# Bước 4: Thu nhỏ ảnh bề mặt theo cạnh tối đa (giữ nguyên tỉ lệ, không phóng to ảnh nhỏ hơn)
echo "[4/6] Thu nhỏ ảnh bề mặt tối đa ${MAX_TEX_SIZE} px (resize)..."
run_gt resize "$STEP_SIMPLIFY" "$STEP_RESIZE" --width "$MAX_TEX_SIZE" --height "$MAX_TEX_SIZE"

# Bước 5: Nén ảnh bề mặt sang WebP để giảm mạnh dung lượng file
echo "[5/6] Nén ảnh bề mặt sang WebP (webp --quality ${WEBP_QUALITY})..."
run_gt webp "$STEP_RESIZE" "$STEP_WEBP" --quality "$WEBP_QUALITY"

# Bước 6: Nén hình học bằng Meshopt (KHÔNG dùng Draco)
echo "[6/6] Nén Meshopt (meshopt --level high)..."
run_gt meshopt "$STEP_WEBP" "$OUTPUT_FILE" --level high

# --- Tổng kết & cảnh báo ---
OUT_BYTES="$(file_size_bytes "$OUTPUT_FILE")"
OUT_MB="$(format_mb "$OUT_BYTES")"
OUT_TRIS="$(count_tris "$OUTPUT_FILE")"

echo ""
echo "=== Hoàn tất ==="
echo "File ra    : $OUTPUT_FILE"
echo "Tam giác   : ${IN_TRIS} -> ${OUT_TRIS}"
echo "Dung lượng : ${IN_MB} MB -> ${OUT_MB} MB (${OUT_BYTES} byte)"

HAS_WARN=0
if [ "$OUT_BYTES" -ge "$WARN_MAX_BYTES" ]; then
  echo "CẢNH BÁO: Dung lượng file ra (${OUT_MB} MB) >= 2 MB! Hãy chạy lại với cạnh ảnh tối đa nhỏ hơn (ví dụ tham số thứ 4 = 512) hoặc giảm thêm số tam giác." >&2
  HAS_WARN=1
fi
if [ "$OUT_TRIS" -ge "$WARN_MAX_TRIS" ]; then
  echo "CẢNH BÁO: Số tam giác file ra (${OUT_TRIS}) >= ${WARN_MAX_TRIS}! Hãy chạy lại với ngưỡng tam giác thấp hơn (ví dụ 30000)." >&2
  HAS_WARN=1
fi
if [ "$HAS_WARN" -eq 0 ]; then
  echo "ĐẠT NGƯỠNG HistoBox (< 2 MB và < 50.000 tam giác)."
fi
