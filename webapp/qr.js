/* Self-contained offline ISO/IEC 18004 QR Code encoder (Byte mode, EC Level M, Versions 1-10).
 * Zero external dependencies or third-party image requests.
 */
(function (root) {
  'use strict';

  const GF_EXP = new Uint8Array(512);
  const GF_LOG = new Uint8Array(256);
  (function initGF() {
    let x = 1;
    for (let i = 0; i < 255; i++) {
      GF_EXP[i] = x;
      GF_LOG[x] = i;
      x <<= 1;
      if (x & 0x100) x ^= 0x11d;
    }
    for (let i = 255; i < 512; i++) {
      GF_EXP[i] = GF_EXP[i - 255];
    }
  })();

  function gfMul(a, b) {
    if (a === 0 || b === 0) return 0;
    return GF_EXP[GF_LOG[a] + GF_LOG[b]];
  }

  function rsGeneratorPoly(degree) {
    let poly = [1];
    for (let i = 0; i < degree; i++) {
      const next = new Array(poly.length + 1).fill(0);
      const factor = GF_EXP[i];
      for (let j = 0; j < poly.length; j++) {
        next[j] ^= poly[j];
        next[j + 1] ^= gfMul(poly[j], factor);
      }
      poly = next;
    }
    return poly;
  }

  function rsRemainder(data, ecCount) {
    const gen = rsGeneratorPoly(ecCount);
    const res = new Uint8Array(ecCount);
    for (let i = 0; i < data.length; i++) {
      const factor = data[i] ^ res[0];
      for (let j = 0; j < ecCount - 1; j++) res[j] = res[j + 1];
      res[ecCount - 1] = 0;
      if (factor !== 0) {
        for (let j = 0; j < ecCount; j++) {
          res[j] ^= gfMul(gen[j + 1], factor);
        }
      }
    }
    return res;
  }

  // EC Level M specs for Versions 1..10:
  // [version, totalCodewords, ecPerBlock, [[numBlocks, dataCodewords], ...], alignmentCenters]
  const VERSION_SPECS = [
    null,
    { v: 1, total: 26, ec: 10, blocks: [[1, 16]], align: [] },
    { v: 2, total: 44, ec: 16, blocks: [[1, 28]], align: [6, 18] },
    { v: 3, total: 70, ec: 26, blocks: [[1, 44]], align: [6, 22] },
    { v: 4, total: 100, ec: 18, blocks: [[2, 32]], align: [6, 26] },
    { v: 5, total: 134, ec: 24, blocks: [[2, 43]], align: [6, 30] },
    { v: 6, total: 172, ec: 16, blocks: [[4, 27]], align: [6, 34] },
    { v: 7, total: 196, ec: 18, blocks: [[4, 31]], align: [6, 22, 38] },
    { v: 8, total: 242, ec: 22, blocks: [[2, 38], [2, 39]], align: [6, 24, 42] },
    { v: 9, total: 292, ec: 22, blocks: [[3, 36], [2, 37]], align: [6, 26, 46] },
    { v: 10, total: 346, ec: 26, blocks: [[4, 43], [1, 44]], align: [6, 28, 50] },
  ];

  function utf8Bytes(str) {
    if (typeof TextEncoder !== 'undefined') {
      return Array.from(new TextEncoder().encode(String(str)));
    }
    const out = [];
    const s = unescape(encodeURIComponent(String(str)));
    for (let i = 0; i < s.length; i++) out.push(s.charCodeAt(i));
    return out;
  }

  function dataCapacityBytes(spec) {
    let sum = 0;
    for (const [count, cw] of spec.blocks) sum += count * cw;
    return sum;
  }

  function pickVersion(byteLen) {
    for (let v = 1; v < VERSION_SPECS.length; v++) {
      const spec = VERSION_SPECS[v];
      const capBits = dataCapacityBytes(spec) * 8;
      const countBits = v <= 9 ? 8 : 16;
      const neededBits = 4 + countBits + byteLen * 8;
      if (neededBits <= capBits) return spec;
    }
    throw new Error('QR payload exceeds max supported length (213 UTF-8 bytes)');
  }

  function encodeDataCodewords(bytes, spec) {
    const capBytes = dataCapacityBytes(spec);
    const capBits = capBytes * 8;
    const bits = [];
    function pushBits(val, len) {
      for (let i = len - 1; i >= 0; i--) bits.push((val >>> i) & 1);
    }
    // Mode indicator: Byte = 0100
    pushBits(0x4, 4);
    pushBits(bytes.length, spec.v <= 9 ? 8 : 16);
    for (const b of bytes) pushBits(b, 8);
    // Terminator (up to 4 zeros)
    const term = Math.min(4, capBits - bits.length);
    for (let i = 0; i < term; i++) bits.push(0);
    while (bits.length % 8 !== 0) bits.push(0);

    const codewords = [];
    for (let i = 0; i < bits.length; i += 8) {
      let val = 0;
      for (let j = 0; j < 8; j++) val = (val << 1) | bits[i + j];
      codewords.push(val);
    }
    const pads = [0xec, 0x11];
    let p = 0;
    while (codewords.length < capBytes) {
      codewords.push(pads[p++ & 1]);
    }
    return codewords;
  }

  function interleaveBlocks(dataCw, spec) {
    const dataBlocks = [];
    const ecBlocks = [];
    let offset = 0;
    for (const [count, cwLen] of spec.blocks) {
      for (let b = 0; b < count; b++) {
        const slice = dataCw.slice(offset, offset + cwLen);
        offset += cwLen;
        dataBlocks.push(slice);
        ecBlocks.push(rsRemainder(slice, spec.ec));
      }
    }
    const out = [];
    const maxDataLen = Math.max(...dataBlocks.map((b) => b.length));
    for (let i = 0; i < maxDataLen; i++) {
      for (const blk of dataBlocks) {
        if (i < blk.length) out.push(blk[i]);
      }
    }
    for (let i = 0; i < spec.ec; i++) {
      for (const blk of ecBlocks) out.push(blk[i]);
    }
    return out;
  }

  function bchFormatBits(maskIdx) {
    // EC Level M = 00
    const data = (0x00 << 3) | (maskIdx & 7);
    let rem = data << 10;
    const gen = 0x537;
    for (let i = 14; i >= 10; i--) {
      if ((rem >>> i) & 1) rem ^= gen << (i - 10);
    }
    return ((data << 10) | rem) ^ 0x5412;
  }

  function bchVersionBits(version) {
    let rem = version << 12;
    const gen = 0x1f25;
    for (let i = 17; i >= 12; i--) {
      if ((rem >>> i) & 1) rem ^= gen << (i - 12);
    }
    return (version << 12) | rem;
  }

  function createEmptyGrid(size) {
    return Array.from({ length: size }, () => new Int8Array(size)); // 0=unset, 1=light, 2=dark
  }

  function placeFinder(grid, isFunc, r0, c0) {
    const size = grid.length;
    for (let dr = -1; dr <= 7; dr++) {
      for (let dc = -1; dc <= 7; dc++) {
        const r = r0 + dr;
        const c = c0 + dc;
        if (r < 0 || r >= size || c < 0 || c >= size) continue;
        const inOuter = dr >= 0 && dr <= 6 && dc >= 0 && dc <= 6;
        const dark =
          inOuter &&
          (dr === 0 ||
            dr === 6 ||
            dc === 0 ||
            dc === 6 ||
            (dr >= 2 && dr <= 4 && dc >= 2 && dc <= 4));
        grid[r][c] = dark ? 2 : 1;
        isFunc[r][c] = 1;
      }
    }
  }

  function placeAlignment(grid, isFunc, cr, cc) {
    for (let dr = -2; dr <= 2; dr++) {
      for (let dc = -2; dc <= 2; dc++) {
        const dist = Math.max(Math.abs(dr), Math.abs(dc));
        grid[cr + dr][cc + dc] = dist === 1 ? 1 : 2;
        isFunc[cr + dr][cc + dc] = 1;
      }
    }
  }

  function reserveFunctionPatterns(grid, isFunc, spec) {
    const size = grid.length;
    placeFinder(grid, isFunc, 0, 0);
    placeFinder(grid, isFunc, 0, size - 7);
    placeFinder(grid, isFunc, size - 7, 0);

    // Timing patterns
    for (let i = 8; i < size - 8; i++) {
      const dark = i % 2 === 0 ? 2 : 1;
      if (!isFunc[6][i]) {
        grid[6][i] = dark;
        isFunc[6][i] = 1;
      }
      if (!isFunc[i][6]) {
        grid[i][6] = dark;
        isFunc[i][6] = 1;
      }
    }

    // Alignment patterns
    const centers = spec.align;
    for (let i = 0; i < centers.length; i++) {
      for (let j = 0; j < centers.length; j++) {
        const r = centers[i];
        const c = centers[j];
        if (isFunc[r][c]) continue;
        placeAlignment(grid, isFunc, r, c);
      }
    }

    // Dark module + format info reserve
    grid[size - 8][8] = 2;
    isFunc[size - 8][8] = 1;
    for (let i = 0; i < 9; i++) {
      if (i !== 6) {
        isFunc[8][i] = 1;
        isFunc[i][8] = 1;
      }
    }
    for (let i = size - 8; i < size; i++) {
      isFunc[8][i] = 1;
      isFunc[i][8] = 1;
    }

    // Version info reserve (>= 7)
    if (spec.v >= 7) {
      const vBits = bchVersionBits(spec.v);
      for (let i = 0; i < 18; i++) {
        const dark = ((vBits >>> i) & 1) ? 2 : 1;
        const a = Math.floor(i / 3);
        const b = size - 11 + (i % 3);
        grid[a][b] = dark;
        isFunc[a][b] = 1;
        grid[b][a] = dark;
        isFunc[b][a] = 1;
      }
    }
  }

  function writeFormatBits(grid, maskIdx) {
    const size = grid.length;
    const fmt = bchFormatBits(maskIdx);
    const coords1 = [
      [8, 0], [8, 1], [8, 2], [8, 3], [8, 4], [8, 5], [8, 7], [8, 8],
      [7, 8], [5, 8], [4, 8], [3, 8], [2, 8], [1, 8], [0, 8],
    ];
    const coords2 = [
      [size - 1, 8], [size - 2, 8], [size - 3, 8], [size - 4, 8],
      [size - 5, 8], [size - 6, 8], [size - 7, 8],
      [8, size - 8], [8, size - 7], [8, size - 6], [8, size - 5],
      [8, size - 4], [8, size - 3], [8, size - 2], [8, size - 1],
    ];
    for (let i = 0; i < 15; i++) {
      const dark = ((fmt >>> i) & 1) ? 2 : 1;
      grid[coords1[i][0]][coords1[i][1]] = dark;
      grid[coords2[i][0]][coords2[i][1]] = dark;
    }
  }

  function maskBit(maskIdx, r, c) {
    switch (maskIdx) {
      case 0: return (r + c) % 2 === 0;
      case 1: return r % 2 === 0;
      case 2: return c % 3 === 0;
      case 3: return (r + c) % 3 === 0;
      case 4: return (Math.floor(r / 2) + Math.floor(c / 3)) % 2 === 0;
      case 5: return ((r * c) % 2) + ((r * c) % 3) === 0;
      case 6: return (((r * c) % 2) + ((r * c) % 3)) % 2 === 0;
      case 7: return (((r + c) % 2) + ((r * c) % 3)) % 2 === 0;
      default: return false;
    }
  }

  function placeDataBits(grid, isFunc, codewords) {
    const size = grid.length;
    const totalBits = codewords.length * 8;
    let bitIdx = 0;
    let up = true;
    for (let col = size - 1; col >= 1; col -= 2) {
      if (col === 6) col--;
      for (let step = 0; step < size; step++) {
        const r = up ? size - 1 - step : step;
        for (let dx = 0; dx < 2; dx++) {
          const c = col - dx;
          if (isFunc[r][c]) continue;
          let bit = 0;
          if (bitIdx < totalBits) {
            bit = (codewords[bitIdx >>> 3] >>> (7 - (bitIdx & 7))) & 1;
            bitIdx++;
          }
          grid[r][c] = bit ? 2 : 1;
        }
      }
      up = !up;
    }
  }

  function applyMask(baseGrid, isFunc, maskIdx) {
    const size = baseGrid.length;
    const g = baseGrid.map((row) => new Int8Array(row));
    for (let r = 0; r < size; r++) {
      for (let c = 0; c < size; c++) {
        if (!isFunc[r][c] && maskBit(maskIdx, r, c)) {
          g[r][c] = g[r][c] === 2 ? 1 : 2;
        }
      }
    }
    writeFormatBits(g, maskIdx);
    return g;
  }

  function penaltyScore(grid) {
    const n = grid.length;
    let score = 0;
    // Rule 1: consecutive runs
    for (let r = 0; r < n; r++) {
      let runLen = 1;
      for (let c = 1; c < n; c++) {
        if (grid[r][c] === grid[r][c - 1]) {
          runLen++;
          if (runLen === 5) score += 3;
          else if (runLen > 5) score += 1;
        } else {
          runLen = 1;
        }
      }
    }
    for (let c = 0; c < n; c++) {
      let runLen = 1;
      for (let r = 1; r < n; r++) {
        if (grid[r][c] === grid[r - 1][c]) {
          runLen++;
          if (runLen === 5) score += 3;
          else if (runLen > 5) score += 1;
        } else {
          runLen = 1;
        }
      }
    }
    // Rule 2: 2x2 blocks
    for (let r = 0; r < n - 1; r++) {
      for (let c = 0; c < n - 1; c++) {
        const v = grid[r][c];
        if (v === grid[r][c + 1] && v === grid[r + 1][c] && v === grid[r + 1][c + 1]) {
          score += 3;
        }
      }
    }
    // Rule 4: dark ratio balance
    let dark = 0;
    for (let r = 0; r < n; r++) {
      for (let c = 0; c < n; c++) {
        if (grid[r][c] === 2) dark++;
      }
    }
    const pct = (dark * 100) / (n * n);
    score += Math.floor(Math.abs(pct - 50) / 5) * 10;
    return score;
  }

  function generateMatrix(text) {
    const bytes = utf8Bytes(text);
    const spec = pickVersion(bytes.length);
    const size = spec.v * 4 + 17;
    const dataCw = encodeDataCodewords(bytes, spec);
    const finalCw = interleaveBlocks(dataCw, spec);

    const baseGrid = createEmptyGrid(size);
    const isFunc = createEmptyGrid(size);
    reserveFunctionPatterns(baseGrid, isFunc, spec);
    placeDataBits(baseGrid, isFunc, finalCw);

    let bestGrid = null;
    let bestScore = Infinity;
    for (let m = 0; m < 8; m++) {
      const candidate = applyMask(baseGrid, isFunc, m);
      const sc = penaltyScore(candidate);
      if (sc < bestScore) {
        bestScore = sc;
        bestGrid = candidate;
      }
    }
    return bestGrid.map((row) => Array.from(row, (v) => v === 2));
  }

  function renderSvg(text, opts) {
    const options = opts || {};
    const margin = Number.isInteger(options.margin) ? options.margin : 4;
    const fg = options.fg || '#1B3258';
    const bg = options.bg || '#FFFFFF';
    const sizePx = options.size || 240;
    const matrix = generateMatrix(text);
    const n = matrix.length;
    const viewSize = n + margin * 2;
    const parts = [];
    for (let r = 0; r < n; r++) {
      for (let c = 0; c < n; c++) {
        if (matrix[r][c]) {
          parts.push(`M${c + margin},${r + margin}h1v1h-1z`);
        }
      }
    }
    return (
      `<svg xmlns="http://www.w3.org/2000/svg" width="${sizePx}" height="${sizePx}" ` +
      `viewBox="0 0 ${viewSize} ${viewSize}" shape-rendering="crispEdges" role="img" aria-label="QR Code">` +
      `<rect width="${viewSize}" height="${viewSize}" fill="${bg}"/>` +
      `<path d="${parts.join('')}" fill="${fg}"/>` +
      `</svg>`
    );
  }

  const api = { generateMatrix, renderSvg };
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = api;
  }
  root.CroweQR = api;
})(typeof globalThis !== 'undefined' ? globalThis : window);
