/*
 * qrcode-gen.js – Bộ sinh mã QR chạy hoàn toàn không mạng cho HistoBox (chuẩn ISO/IEC 18004).
 * Hỗ trợ chế độ Byte (UTF-8), phiên bản 1–10 (tối đa 271 byte ở mức L, 213 byte ở mức M),
 * đầy đủ mã sửa lỗi Reed-Solomon GF(256), 8 mặt nạ tối ưu và hàm vẽ ra <canvas> hoặc chuỗi SVG.
 * Giấy phép: MIT (xem vendor/qrcode/LICENSE.txt).
 */
(function (root) {
  'use strict';

  // Bảng tham số phiên bản 1–10 cho 4 mức sửa lỗi: [L, M, Q, H]
  // Mỗi mục: [eccCodewordsPerBlock, numBlocks]
  // Tổng số byte dữ liệu + ECC của từng phiên bản QR (ISO/IEC 18004 Table 9)
  const TOTAL_CW = [0, 26, 44, 70, 100, 134, 172, 196, 242, 292, 346];
  const ECC_TABLE = {
    //             v1       v2       v3       v4       v5        v6        v7        v8        v9        v10
    L: [null, [7, 1],  [10, 1], [15, 1], [20, 1], [26, 1],  [18, 2],  [20, 2],  [24, 2],  [30, 2],  [18, 4]],
    M: [null, [10, 1], [16, 1], [26, 1], [18, 2], [24, 2],  [16, 4],  [18, 4],  [22, 4],  [22, 5],  [26, 5]],
    Q: [null, [13, 1], [22, 1], [18, 2], [26, 2], [18, 4],  [24, 4],  [18, 6],  [22, 6],  [20, 8],  [24, 8]],
    H: [null, [17, 1], [28, 1], [22, 2], [16, 4], [22, 4],  [28, 4],  [26, 5],  [26, 6],  [24, 8],  [28, 8]],
  };
  // Định dạng mức sửa lỗi (2 bit) theo chuẩn QR: L=01, M=00, Q=11, H=10
  const ECL_BITS = { L: 1, M: 0, Q: 3, H: 2 };

  // Vị trí tâm ô căn chỉnh (alignment patterns) cho phiên bản 2–10
  const ALIGN_POS = [
    null,
    [],
    [6, 18],
    [6, 22],
    [6, 26],
    [6, 30],
    [6, 34],
    [6, 22, 38],
    [6, 24, 42],
    [6, 26, 46],
    [6, 28, 50],
  ];

  // Phép nhân trong trường hữu hạn GF(256) với đa thức nguyên thủy 0x11D
  function gfMul(a, b) {
    let r = 0;
    for (let i = 7; i >= 0; i--) {
      r = (r << 1) ^ ((r >>> 7) * 0x11d);
      if ((b >>> i) & 1) r ^= a;
    }
    return r;
  }

  // Đa thức sinh Reed-Solomon bậc degree
  function rsDivisor(degree) {
    const res = new Uint8Array(degree);
    res[degree - 1] = 1;
    let root = 1;
    for (let i = 0; i < degree; i++) {
      for (let j = 0; j < degree; j++) {
        res[j] = gfMul(res[j], root);
        if (j + 1 < degree) res[j] ^= res[j + 1];
      }
      root = gfMul(root, 0x02);
    }
    return res;
  }

  // Tính byte sửa lỗi Reed-Solomon cho 1 khối dữ liệu
  function rsRemainder(data, divisor) {
    const res = new Uint8Array(divisor.length);
    for (let i = 0; i < data.length; i++) {
      const factor = data[i] ^ res[0];
      res.copyWithin(0, 1);
      res[res.length - 1] = 0;
      for (let j = 0; j < divisor.length; j++) {
        res[j] ^= gfMul(divisor[j], factor);
      }
    }
    return res;
  }

  // Mã hóa chuỗi UTF-8 thành mảng byte
  function toUtf8Bytes(str) {
    if (typeof TextEncoder !== 'undefined') {
      return Array.from(new TextEncoder().encode(str));
    }
    const out = [];
    for (let i = 0; i < str.length; i++) {
      const c = str.charCodeAt(i);
      if (c < 0x80) out.push(c);
      else if (c < 0x800) out.push(0xc0 | (c >> 6), 0x80 | (c & 0x3f));
      else out.push(0xe0 | (c >> 12), 0x80 | ((c >> 6) & 0x3f), 0x80 | (c & 0x3f));
    }
    return out;
  }

  // Chọn phiên bản nhỏ nhất (1..10) chứa vừa dữ liệu Byte
  function pickVersion(byteLen, ecl) {
    for (let v = 1; v <= 10; v++) {
      const [eccPerBlock, numBlocks] = ECC_TABLE[ecl][v];
      const dataCapBytes = TOTAL_CW[v] - eccPerBlock * numBlocks;
      const charCountBits = v <= 9 ? 8 : 16;
      const neededBits = 4 + charCountBits + byteLen * 8;
      if (neededBits <= dataCapBytes * 8) return v;
    }
    throw new Error('Chuỗi URL quá dài cho mã QR (tối đa phiên bản 10).');
  }

  // Đóng gói bit dữ liệu + padding + chia khối + tính ECC + xen kẽ (interleave)
  function buildCodewords(bytes, version, ecl) {
    const [eccPerBlock, numBlocks] = ECC_TABLE[ecl][version];
    const totalCw = TOTAL_CW[version];
    const dataCap = totalCw - eccPerBlock * numBlocks;

    const bits = [];
    const pushBits = (val, len) => {
      for (let i = len - 1; i >= 0; i--) bits.push((val >>> i) & 1);
    };

    // Chế độ Byte = 0100
    pushBits(0b0100, 4);
    pushBits(bytes.length, version <= 9 ? 8 : 16);
    for (const b of bytes) pushBits(b, 8);

    // Bit kết thúc (tối đa 4 bit 0)
    const capBits = dataCap * 8;
    const termLen = Math.min(4, capBits - bits.length);
    for (let i = 0; i < termLen; i++) bits.push(0);
    // Căn chẵn 8 bit
    while (bits.length % 8 !== 0) bits.push(0);

    // Chuyển bit thành byte và đệm luân phiên 0xEC, 0x11
    const dataCw = [];
    for (let i = 0; i < bits.length; i += 8) {
      let val = 0;
      for (let j = 0; j < 8; j++) val = (val << 1) | bits[i + j];
      dataCw.push(val);
    }
    const pads = [0xec, 0x11];
    let p = 0;
    while (dataCw.length < dataCap) {
      dataCw.push(pads[p]);
      p ^= 1;
    }

    // Chia thành numBlocks khối (khối ngắn trước, khối dài hơn 1 byte sau)
    const numShort = numBlocks - (totalCw % numBlocks);
    const shortBlockLen = Math.floor(totalCw / numBlocks);
    const shortDataLen = shortBlockLen - eccPerBlock;
    const divisor = rsDivisor(eccPerBlock);

    const blocks = [];
    const eccBlocks = [];
    let offset = 0;
    for (let b = 0; b < numBlocks; b++) {
      const len = shortDataLen + (b < numShort ? 0 : 1);
      const chunk = dataCw.slice(offset, offset + len);
      offset += len;
      blocks.push(chunk);
      eccBlocks.push(rsRemainder(chunk, divisor));
    }

    // Xen kẽ byte dữ liệu rồi đến byte ECC
    const result = [];
    const maxDataLen = shortDataLen + (numShort < numBlocks ? 1 : 0);
    for (let i = 0; i < maxDataLen; i++) {
      for (let b = 0; b < numBlocks; b++) {
        if (i < blocks[b].length) result.push(blocks[b][i]);
      }
    }
    for (let i = 0; i < eccPerBlock; i++) {
      for (let b = 0; b < numBlocks; b++) {
        result.push(eccBlocks[b][i]);
      }
    }
    return result;
  }

  // Vẽ các mẫu cố định (finder, separator, timing, alignment, format/version reserve)
  function createMatrix(version) {
    const size = version * 4 + 17;
    const mod = Array.from({ length: size }, () => new Uint8Array(size));
    const isFunc = Array.from({ length: size }, () => new Uint8Array(size));

    const setFunc = (x, y, dark) => {
      if (x >= 0 && y >= 0 && x < size && y < size) {
        mod[y][x] = dark ? 1 : 0;
        isFunc[y][x] = 1;
      }
    };

    // Timing patterns
    for (let i = 0; i < size; i++) {
      setFunc(6, i, i % 2 === 0);
      setFunc(i, 6, i % 2 === 0);
    }

    // 3 Finder patterns + separator
    const drawFinder = (cx, cy) => {
      for (let dy = -4; dy <= 4; dy++) {
        for (let dx = -4; dx <= 4; dx++) {
          const dist = Math.max(Math.abs(dx), Math.abs(dy));
          setFunc(cx + dx, cy + dy, dist !== 2 && dist !== 4);
        }
      }
    };
    drawFinder(3, 3);
    drawFinder(size - 4, 3);
    drawFinder(3, size - 4);

    // Alignment patterns
    const pos = ALIGN_POS[version];
    for (let i = 0; i < pos.length; i++) {
      for (let j = 0; j < pos.length; j++) {
        if ((i === 0 && j === 0) || (i === 0 && j === pos.length - 1) || (i === pos.length - 1 && j === 0)) {
          continue;
        }
        const cx = pos[i], cy = pos[j];
        for (let dy = -2; dy <= 2; dy++) {
          for (let dx = -2; dx <= 2; dx++) {
            setFunc(cx + dx, cy + dy, Math.max(Math.abs(dx), Math.abs(dy)) !== 1);
          }
        }
      }
    }

    // Dành chỗ cho Format Info (sẽ ghi sau khi chọn mặt nạ)
    // Bỏ qua ô số 6: đó là vạch thời gian (đen), không phải ô định dạng – ghi đè sẽ sai chuẩn
    for (let i = 0; i <= 8; i++) {
      if (i === 6) continue;
      setFunc(8, i, false);
      setFunc(i, 8, false);
    }
    for (let i = 0; i < 8; i++) {
      setFunc(size - 1 - i, 8, false);
      setFunc(8, size - 1 - i, false);
    }
    setFunc(8, size - 8, true); // Dark module cố định

    // Version info cho phiên bản >= 7 (BCH 18,6)
    if (version >= 7) {
      let rem = version;
      for (let i = 0; i < 12; i++) rem = (rem << 1) ^ ((rem >>> 11) * 0x1f25);
      const vBits = (version << 12) | rem;
      for (let i = 0; i < 18; i++) {
        const bit = ((vBits >>> i) & 1) !== 0;
        const a = size - 11 + (i % 3);
        const b = Math.floor(i / 3);
        setFunc(a, b, bit);
        setFunc(b, a, bit);
      }
    }

    return { size, mod, isFunc };
  }

  // Ghi Format Info (BCH 15,5 + XOR 0x5412)
  function drawFormatBits(mod, size, ecl, mask) {
    const data = (ECL_BITS[ecl] << 3) | mask;
    let rem = data;
    for (let i = 0; i < 10; i++) rem = (rem << 1) ^ ((rem >>> 9) * 0x537);
    const bits = ((data << 10) | rem) ^ 0x5412;

    for (let i = 0; i <= 5; i++) mod[i][8] = (bits >>> i) & 1;
    mod[7][8] = (bits >>> 6) & 1;
    mod[8][8] = (bits >>> 7) & 1;
    mod[8][7] = (bits >>> 8) & 1;
    for (let i = 9; i < 15; i++) mod[8][14 - i] = (bits >>> i) & 1;

    for (let i = 0; i < 8; i++) mod[8][size - 1 - i] = (bits >>> i) & 1;
    for (let i = 8; i < 15; i++) mod[size - 15 + i][8] = (bits >>> i) & 1;
    mod[size - 8][8] = 1;
  }

  // Điền bit dữ liệu theo đường zic-zac từ phải sang trái
  function drawCodewords(mod, isFunc, size, codewords) {
    let bitIdx = 0;
    const totalBits = codewords.length * 8;
    for (let right = size - 1; right >= 1; right -= 2) {
      if (right === 6) right = 5; // bỏ qua cột timing 6
      for (let vert = 0; vert < size; vert++) {
        const upward = ((right + 1) & 2) === 0;
        const y = upward ? size - 1 - vert : vert;
        for (let j = 0; j < 2; j++) {
          const x = right - j;
          if (!isFunc[y][x]) {
            let dark = 0;
            if (bitIdx < totalBits) {
              dark = (codewords[bitIdx >>> 3] >>> (7 - (bitIdx & 7))) & 1;
              bitIdx++;
            }
            mod[y][x] = dark;
          }
        }
      }
    }
  }

  function applyMask(mod, isFunc, size, mask) {
    for (let y = 0; y < size; y++) {
      for (let x = 0; x < size; x++) {
        if (isFunc[y][x]) continue;
        let invert = false;
        switch (mask) {
          case 0: invert = (x + y) % 2 === 0; break;
          case 1: invert = y % 2 === 0; break;
          case 2: invert = x % 3 === 0; break;
          case 3: invert = (x + y) % 3 === 0; break;
          case 4: invert = (Math.floor(y / 2) + Math.floor(x / 3)) % 2 === 0; break;
          case 5: invert = ((x * y) % 2) + ((x * y) % 3) === 0; break;
          case 6: invert = (((x * y) % 2) + ((x * y) % 3)) % 2 === 0; break;
          case 7: invert = (((x + y) % 2) + ((x * y) % 3)) % 2 === 0; break;
        }
        if (invert) mod[y][x] ^= 1;
      }
    }
  }

  // Tính điểm phạt để chọn mặt nạ dễ quét nhất
  function penaltyScore(mod, size) {
    let score = 0;
    // Quy tắc 1: chuỗi ô cùng màu liên tiếp >= 5
    for (let y = 0; y < size; y++) {
      let runC = mod[y][0], runL = 1;
      for (let x = 1; x < size; x++) {
        if (mod[y][x] === runC) {
          runL++;
          if (runL === 5) score += 3;
          else if (runL > 5) score += 1;
        } else { runC = mod[y][x]; runL = 1; }
      }
    }
    for (let x = 0; x < size; x++) {
      let runC = mod[0][x], runL = 1;
      for (let y = 1; y < size; y++) {
        if (mod[y][x] === runC) {
          runL++;
          if (runL === 5) score += 3;
          else if (runL > 5) score += 1;
        } else { runC = mod[y][x]; runL = 1; }
      }
    }
    // Quy tắc 2: khối 2x2 cùng màu
    for (let y = 0; y < size - 1; y++) {
      for (let x = 0; x < size - 1; x++) {
        const c = mod[y][x];
        if (c === mod[y][x + 1] && c === mod[y + 1][x] && c === mod[y + 1][x + 1]) score += 3;
      }
    }
    // Quy tắc 4: cân bằng tỉ lệ đen / trắng quanh 50%
    let dark = 0;
    for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) dark += mod[y][x];
    const k = Math.floor(Math.abs(dark * 20 - size * size * 10) / (size * size));
    score += k * 10;
    return score;
  }

  /**
   * Tạo ma trận mã QR từ chuỗi văn bản (URL).
   * @param {string} text
   * @param {'L'|'M'|'Q'|'H'} [ecl='M']
   * @returns {{version:number, size:number, modules:Uint8Array[], ecl:string, mask:number}}
   */
  function encode(text, ecl = 'M') {
    const level = ECC_TABLE[ecl] ? ecl : 'M';
    const bytes = toUtf8Bytes(String(text || ''));
    const version = pickVersion(bytes.length, level);
    const codewords = buildCodewords(bytes, version, level);
    const { size, mod, isFunc } = createMatrix(version);
    drawCodewords(mod, isFunc, size, codewords);

    let bestMask = 0;
    let bestScore = Infinity;
    for (let m = 0; m < 8; m++) {
      applyMask(mod, isFunc, size, m);
      drawFormatBits(mod, size, level, m);
      const s = penaltyScore(mod, size);
      if (s < bestScore) { bestScore = s; bestMask = m; }
      applyMask(mod, isFunc, size, m); // hoàn tác
    }
    applyMask(mod, isFunc, size, bestMask);
    drawFormatBits(mod, size, level, bestMask);
    return { version, size, modules: mod, ecl: level, mask: bestMask };
  }

  /** Vẽ mã QR sắc nét (không mờ nét) vào ngữ cảnh 2D của <canvas>. */
  function drawToCanvas(ctx, qr, x, y, boxSize, opts = {}) {
    const quiet = opts.quiet ?? 2; // số ô viền trống (quiet zone)
    const fg = opts.fg || '#16110d';
    const bg = opts.bg || '#f9f4e7';
    const totalMods = qr.size + quiet * 2;
    const cell = boxSize / totalMods;

    if (bg !== 'transparent') {
      ctx.fillStyle = bg;
      ctx.fillRect(x, y, boxSize, boxSize);
    }
    ctx.fillStyle = fg;
    for (let r = 0; r < qr.size; r++) {
      for (let c = 0; c < qr.size; c++) {
        if (qr.modules[r][c]) {
          // Làm tròn biên để tránh khe hở subpixel giữa các ô đen
          const px = Math.floor(x + (c + quiet) * cell);
          const py = Math.floor(y + (r + quiet) * cell);
          const nx = Math.ceil(x + (c + quiet + 1) * cell);
          const ny = Math.ceil(y + (r + quiet + 1) * cell);
          ctx.fillRect(px, py, nx - px, ny - py);
        }
      }
    }
  }

  /** Xuất chuỗi SVG vector sắc nét cho mã QR. */
  function toSvg(qr, opts = {}) {
    const quiet = opts.quiet ?? 2;
    const fg = opts.fg || '#16110d';
    const bg = opts.bg || '#ffffff';
    const total = qr.size + quiet * 2;
    let d = '';
    for (let r = 0; r < qr.size; r++) {
      for (let c = 0; c < qr.size; c++) {
        if (qr.modules[r][c]) d += `M${c + quiet},${r + quiet}h1v1h-1z`;
      }
    }
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${total} ${total}" shape-rendering="crispEdges">` +
      `<rect width="100%" height="100%" fill="${bg}"/><path d="${d}" fill="${fg}"/></svg>`;
  }

  root.HistoQR = { encode, drawToCanvas, toSvg };
})(typeof window !== 'undefined' ? window : globalThis);
