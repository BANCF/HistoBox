<#
.SYNOPSIS
  Tối ưu mô hình 3D (.glb) cho HistoBox trên Windows PowerShell.

.DESCRIPTION
  Bản PowerShell tương đương tools/optimize-model.sh.
  Chạy 6 bước với @gltf-transform/cli phiên bản ghim cố định (KHÔNG dùng Draco):
    1. dedup    – gộp dữ liệu trùng lặp
    2. weld     – hàn các đỉnh trùng nhau
    3. simplify – giảm số tam giác về dưới ngưỡng mục tiêu (mặc định 45.000)
    4. resize   – thu nhỏ ảnh bề mặt tối đa theo cạnh ảnh tối đa (mặc định 1024 x 1024 px)
    5. webp     – nén ảnh bề mặt sang WebP (chất lượng 80) để giảm mạnh dung lượng file
    6. meshopt  – nén hình học bằng Meshopt

.EXAMPLE
  .\tools\optimize-model.ps1 coc-bach-dang-goc.glb assets\models\TRAN-SK01.glb
  .\tools\optimize-model.ps1 coc-bach-dang-goc.glb assets\models\TRAN-SK01.glb 35000
  .\tools\optimize-model.ps1 coc-bach-dang-goc.glb assets\models\TRAN-SK01.glb 45000 512
#>

[CmdletBinding()]
param(
  [Parameter(Mandatory = $true, Position = 0)]
  [string]$InputFile,

  [Parameter(Mandatory = $true, Position = 1)]
  [string]$OutputFile,

  [Parameter(Mandatory = $false, Position = 2)]
  [int]$MaxTris = 45000,

  [Parameter(Mandatory = $false, Position = 3)]
  [int]$MaxTexSize = 1024
)

$ErrorActionPreference = 'Stop'

# Phiên bản @gltf-transform/cli ghim cố định (khớp với tools/optimize-model.sh)
$GltfTransformVersion = '4.5.1'
$GltfTransformPkg = "@gltf-transform/cli@$GltfTransformVersion"

# Ngưỡng cảnh báo theo đặc tả HistoBox (docs/02-dac-ta-he-thong.md)
$WarnMaxBytes = 2097152   # 2 MB (2 * 1024 * 1024 byte)
$WarnMaxTris  = 50000     # 50.000 tam giác
$WebpQuality  = 80        # Chất lượng nén ảnh bề mặt WebP (thang 1–100)

if (-not (Test-Path -LiteralPath $InputFile -PathType Leaf)) {
  Write-Error "Không tìm thấy file đầu vào: $InputFile"
  exit 1
}

if ($MaxTris -le 0) {
  Write-Error "MaxTris phải là số nguyên dương (nhận được: $MaxTris)"
  exit 1
}

if ($MaxTexSize -le 0) {
  Write-Error "MaxTexSize phải là số nguyên dương (nhận được: $MaxTexSize)"
  exit 1
}

if (-not (Get-Command node -ErrorAction SilentlyContinue) -or -not (Get-Command npx -ErrorAction SilentlyContinue)) {
  Write-Error "Cần cài Node.js (gồm lệnh node và npx) để chạy @gltf-transform/cli."
  exit 1
}

# Tạo thư mục cha của file đầu ra nếu chưa tồn tại
$OutParent = Split-Path -Parent $OutputFile
if ($OutParent -and -not (Test-Path -LiteralPath $OutParent)) {
  New-Item -ItemType Directory -Force -Path $OutParent | Out-Null
}

# Đếm tổng số tam giác của file .glb / .gltf bằng Node.js (dùng dấu nháy đơn trong JS để tránh lỗi truyền nháy kép của PowerShell 5.1)
function Get-GlbTriangles {
  param([string]$FilePath)
  $js = @'
const fs = require('fs');
const buf = fs.readFileSync(process.argv[1]);
let gltf;
if (buf.length >= 20 && buf.toString('ascii', 0, 4) === 'glTF') {
  const jsonLen = buf.readUInt32LE(12);
  const jsonType = buf.readUInt32LE(16);
  if (jsonType !== 0x4E4F534A) throw new Error('Khong tim thay khoi JSON trong file GLB');
  gltf = JSON.parse(buf.slice(20, 20 + jsonLen).toString('utf8'));
} else {
  gltf = JSON.parse(buf.toString('utf8'));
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
const nodes = (gltf.nodes || []).filter(n => typeof n.mesh === 'number');
let total = 0;
if (nodes.length > 0) {
  for (const n of nodes) total += meshTris(n.mesh);
} else {
  for (let i = 0; i < meshes.length; i++) total += meshTris(i);
}
console.log(total);
'@
  $out = & node -e $js $FilePath
  if ($LASTEXITCODE -ne 0) { throw "Không đếm được số tam giác của $FilePath" }
  return [int]($out | Select-Object -Last 1)
}

function Invoke-GltfTransform {
  param([string[]]$CliArgs)
  & npx -y $GltfTransformPkg @CliArgs
  if ($LASTEXITCODE -ne 0) {
    throw "Lệnh gltf-transform thất bại (mã thoát $LASTEXITCODE): $($CliArgs -join ' ')"
  }
}

function Get-RatioString {
  param([int]$Target, [int]$Current, [double]$Factor = 1.0)
  $r = ($Target / [math]::Max(1, $Current)) * $Factor
  $r = [math]::Min(0.99, [math]::Max(0.001, $r))
  return $r.ToString('0.000000', [System.Globalization.CultureInfo]::InvariantCulture)
}

# Tạo thư mục tạm riêng, tự dọn sạch trong khối finally
$TmpDir = Join-Path ([System.IO.Path]::GetTempPath()) ("histobox-opt-" + [System.Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force -Path $TmpDir | Out-Null

try {
  $StepDedup    = Join-Path $TmpDir '1-dedup.glb'
  $StepWeld     = Join-Path $TmpDir '2-weld.glb'
  $StepSimplify = Join-Path $TmpDir '3-simplify.glb'
  $StepResize   = Join-Path $TmpDir '4-resize.glb'
  $StepWebp     = Join-Path $TmpDir '5-webp.glb'

  $InBytes = (Get-Item -LiteralPath $InputFile).Length
  $InMb    = ($InBytes / 1MB).ToString('0.00', [System.Globalization.CultureInfo]::InvariantCulture)
  $InTris  = Get-GlbTriangles -FilePath $InputFile

  Write-Host "=== Tối ưu mô hình 3D HistoBox ($GltfTransformPkg) ==="
  Write-Host "Đầu vào  : $InputFile"
  Write-Host "Ban đầu  : $InTris tam giác | $InMb MB ($InBytes byte)"
  Write-Host "Mục tiêu : <= $MaxTris tam giác | ảnh <= $MaxTexSize px (WebP q=$WebpQuality) | nén Meshopt"
  Write-Host ""

  # Bước 1: Gộp dữ liệu trùng lặp
  Write-Host "[1/6] Gộp dữ liệu trùng lặp (dedup)..."
  Invoke-GltfTransform @('dedup', $InputFile, $StepDedup)

  # Bước 2: Hàn các đỉnh trùng vị trí
  Write-Host "[2/6] Hàn đỉnh trùng nhau (weld)..."
  Invoke-GltfTransform @('weld', $StepDedup, $StepWeld)

  # Bước 3: Giảm số tam giác nếu vượt ngưỡng
  $CurTris = Get-GlbTriangles -FilePath $StepWeld
  if ($CurTris -gt $MaxTris) {
    $Ratio = Get-RatioString -Target $MaxTris -Current $CurTris -Factor 0.96
    Write-Host "[3/6] Giảm lưới (simplify): $CurTris -> mục tiêu <= $MaxTris tam giác (ratio=$Ratio, error=0.01)..."
    Invoke-GltfTransform @('simplify', $StepWeld, $StepSimplify, '--ratio', $Ratio, '--error', '0.01')

    $AfterTris = Get-GlbTriangles -FilePath $StepSimplify
    if ($AfterTris -gt $MaxTris) {
      Write-Host "      Còn $AfterTris tam giác (> $MaxTris), thử lại với error=0.1..."
      Invoke-GltfTransform @('simplify', $StepWeld, $StepSimplify, '--ratio', $Ratio, '--error', '0.1')
      $AfterTris = Get-GlbTriangles -FilePath $StepSimplify
    }
    if ($AfterTris -gt $MaxTris) {
      $RatioTight = Get-RatioString -Target $MaxTris -Current $CurTris -Factor 0.92
      Write-Host "      Còn $AfterTris tam giác (> $MaxTris), thử lại với error=1 (ratio=$RatioTight)..."
      Invoke-GltfTransform @('simplify', $StepWeld, $StepSimplify, '--ratio', $RatioTight, '--error', '1')
    }
  } else {
    Write-Host "[3/6] Bỏ qua giảm lưới (hiện có $CurTris tam giác <= $MaxTris)."
    Copy-Item -LiteralPath $StepWeld -Destination $StepSimplify -Force
  }

  # Bước 4: Thu nhỏ ảnh bề mặt theo cạnh tối đa (giữ tỉ lệ, không phóng to ảnh nhỏ hơn)
  Write-Host "[4/6] Thu nhỏ ảnh bề mặt tối đa $MaxTexSize px (resize)..."
  Invoke-GltfTransform @('resize', $StepSimplify, $StepResize, '--width', "$MaxTexSize", '--height', "$MaxTexSize")

  # Bước 5: Nén ảnh bề mặt sang WebP để giảm mạnh dung lượng file
  Write-Host "[5/6] Nén ảnh bề mặt sang WebP (webp --quality $WebpQuality)..."
  Invoke-GltfTransform @('webp', $StepResize, $StepWebp, '--quality', "$WebpQuality")

  # Bước 6: Nén hình học bằng Meshopt (KHÔNG dùng Draco)
  Write-Host "[6/6] Nén Meshopt (meshopt --level high)..."
  Invoke-GltfTransform @('meshopt', $StepWebp, $OutputFile, '--level', 'high')

  # Tổng kết và cảnh báo ngưỡng
  $OutBytes = (Get-Item -LiteralPath $OutputFile).Length
  $OutMb    = ($OutBytes / 1MB).ToString('0.00', [System.Globalization.CultureInfo]::InvariantCulture)
  $OutTris  = Get-GlbTriangles -FilePath $OutputFile

  Write-Host ""
  Write-Host "=== Hoàn tất ==="
  Write-Host "File ra    : $OutputFile"
  Write-Host "Tam giác   : $InTris -> $OutTris"
  Write-Host "Dung lượng : $InMb MB -> $OutMb MB ($OutBytes byte)"

  $HasWarn = $false
  if ($OutBytes -ge $WarnMaxBytes) {
    Write-Warning "Dung lượng file ra ($OutMb MB) >= 2 MB! Hãy chạy lại với cạnh ảnh tối đa nhỏ hơn (ví dụ tham số thứ 4 = 512) hoặc giảm thêm số tam giác."
    $HasWarn = $true
  }
  if ($OutTris -ge $WarnMaxTris) {
    Write-Warning "Số tam giác file ra ($OutTris) >= $WarnMaxTris! Hãy chạy lại với ngưỡng tam giác thấp hơn (ví dụ 30000)."
    $HasWarn = $true
  }
  if (-not $HasWarn) {
    Write-Host "ĐẠT NGƯỠNG HistoBox (< 2 MB và < 50.000 tam giác)."
  }
} finally {
  if (Test-Path -LiteralPath $TmpDir) {
    Remove-Item -LiteralPath $TmpDir -Recurse -Force -ErrorAction SilentlyContinue
  }
}
