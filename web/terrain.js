// Pijakan semua tempat (murni matematika, dipakai mesin render, uji pijakan, DAN uji tembus).
const h2 = (x, y) => { let n = Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263) | 0; n = Math.imul(n ^ n >>> 13, 1274126177); return ((n ^ n >>> 16) >>> 0) / 4294967296; };
export const vn = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return (h2(i, j) * (1 - u) + h2(i + 1, j) * u) * (1 - v) + (h2(i, j + 1) * (1 - u) + h2(i + 1, j + 1) * u) * v; };
export const fbm = (x, y, o = 4) => { let s = 0, a = .5; for (let k = 0; k < o; k++) { s += a * vn(x, y); x = x * 2.03 + 17.1; y = y * 2.03 + 9.7; a *= .5; } return s; };
export const ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const lerp = (a, b, t) => a + (b - a) * t;
/** geladak lantai dua menara: tinggi, setengah lebar, letak pagar utara, tinggi pagar */
export const GELADAK = { y: 118, w: 24, zp: -23.4, pagar: .95 };
/** tangga besi di lantai satu: anak tangga ke k menutup x0 + k*lari .. x0 + (k+1)*lari pada tinggi y + (k+1)*naik */
export const TG = { x0: -1.4, y: 61, lari: .30, naik: .145, n: 13, z: -32.6, lebar: 1.7, bordes: 2.6 };
/** Seine: garis tengah dan setengah lebar */
export const seine = (x) => -205 - 70 * Math.sin((x + 160) * .0022) - .00006 * x * x, LEBAR_S = 58;
/** jarak ke tepi sungai masa kecil: negatif di air. Sungai datang dari -z lalu berbelok ke +x di depan bukit kecil tempat anak-anak berdiri */
export const tepiS = (x, z) => { const kt = (cx, cz, hx, hz) => { const a = Math.abs(x - cx) - hx, b = Math.abs(z - cz) - hz; return Math.hypot(Math.max(a, 0), Math.max(b, 0)) + Math.min(Math.max(a, b), 0); }; return Math.min(kt(0, -190, 24, 216), kt(176, 14, 200, 12)) + 1.6 * (vn(x * .12 + 5, z * .12) - .5) * ss(8, 20, Math.hypot(x, z - 31)); };
export const ground = (set, x, z) => {
  if (set === 'atas') return Math.abs(x) <= GELADAK.w && z >= GELADAK.zp - .35 && z <= 24 ? GELADAK.y : 0;
  if (set === 'tangga') { const k = Math.floor((x - TG.x0) / TG.lari); if (Math.abs(z - TG.z) > TG.lebar / 2 || k < 0) return TG.y; if (k < TG.n) return TG.y + (k + 1) * TG.naik; return x < TG.x0 + TG.n * TG.lari + TG.bordes ? TG.y + TG.n * TG.naik : TG.y; }
  if (set === 'sungai') { const d = tepiS(x, z), jl = ss(27, 33, Math.abs(x)) * (1 - ss(5, 17, Math.abs(z))); let y = lerp(-1.8, 1.2, ss(-3, 2.6, d)); y += 3.2 * ss(14, 60, d) * fbm(x * .03 + 3, z * .03 + 8, 3); return lerp(y, 8.7, jl); }
  return 0; };
