# Erika Eiffel (@aeydmotion)

1080x1920, 30 fps, 1776 frame (59,2 detik), 28 gambar dengan rata-rata 2,11 detik. Semua set, tokoh, musik, dan efek dibuat dari kode; tidak ada gambar, model, atau suara unduhan selain voiceover dan font.

## Menjalankan di GitHub
1. Taruh seluruh isi folder ini di akar repositori, termasuk folder `.github` (sering tersembunyi).
2. Tab Actions > **Render Erika Eiffel** > Run workflow. Gerbang jalan dulu; kalau ada butir gagal, termasuk satu tabrakan saja, render tidak dimulai. Setelah itu 12 mesin merender 148 frame masing-masing, lalu satu mesin mencampur suara dan meng-encode.
3. Ambil `erika-eiffel-mp4` di bagian Artifacts.

Lokal: `npm install && npx playwright install chromium`, `node check.mjs`, `node render.mjs frames 0-1775`, `bash finish.sh`. Intipan: `SCALE=.5 node render.mjs cek "0,722,1745"`.

## Library dan aset
Node 22, playwright 1.63.0 (Chromium), Python 3 + numpy, ffmpeg. Font Anton sudah ada di `web/fonts`. `sheet.py` (opsional) memakai Pillow. Tidak ada aset lain yang perlu dicari.

## Suara narator
`voiceover.wav` lengkap sampai "Don't forget to follow @aeydmotion"; tidak ada sambungan. Waktu tiap kata di `web/words.js` diperkirakan dari jeda dan suku kata oleh `timing.py`. Kalau rekamannya diganti: `python3 timing.py voiceover.wav naskah.txt --out work`, sesuaikan `TOTAL` di `web/story.js` serta `T` dan `D` di `finish.sh`, lalu `node check.mjs`.

## Pemeriksa tabrakan (`tabrakan.mjs`)
Jalan otomatis di dalam `check.mjs`, bisa juga sendiri: `node tabrakan.mjs` atau `node tabrakan.mjs 692-750`. Memeriksa setiap frame, termasuk kedua lapisan saat transisi, dengan segitiga dan siluet yang sama dengan yang dilukis.
- tokoh x benda: kepala, badan, pakaian, kaki, sepatu, lengan, tangan, dan tiap jari
- tokoh x tokoh: bidang yang bersilangan atau berjarak kurang dari 10 cm saat bertindihan di layar
- benda x benda: segitiga berpotongan, atau satu benda seluruhnya di dalam benda padat lain
- benda dan tokoh x tanah, lantai, dinding, batang pohon; telapak melayang atau tenggelam
- duduk: pinggul harus setinggi permukaan bangku (toleransi 3 cm)
- menara: geladak, pagar, kolom besi, dan tiap anak tangga; telapak harus tepat di atas anak tangga (toleransi 2 cm)
- genggaman: di antara telapak dan empat jari harus ada benda, paling jauh 4,5 cm
- gambar tokoh tidak boleh terpotong tepi kartunya
- kamera tidak boleh masuk ke tanah, air, benda, pohon, atau wajah

Pengecualian yang disengaja: rangka jembatan yang runtuh boleh masuk ke AIR, anak panah menancap di sasaran, paku menancap di papan, tiang spanduk tertanam di tanah, tali terikat pada ujungnya.
Pemeriksa sudah diuji dengan 14 pelanggaran buatan (kaki masuk anak tangga, tubuh menembus pagar, bangku masuk badan, busur lepas dari tangan, dan lainnya); semuanya ditolak.
Cara tangan memegang: telapak digambar di belakang benda, empat jari digambar di depannya (`lapisKartu`, `pegangBatang`, `gapai`, `bawaBusur`, `panahan` di `web/story.js`).

## Isi
| File | Isi |
|---|---|
| `web/story.js` | naskah gambar: cahaya, kamera, akting, benda di tangan, transisi, daftar bunyi, subtitle |
| `web/world.js`, `web/terrain.js` | menara Eiffel, geladak dan tangga, Paris, jembatan baja, lapangan panah, kantor, kamar, studio, semua benda, pijakan |
| `web/stickman.js` | Erika (kecil, remaja, 2004, upacara, sekarang), narator, petugas, enam teman; kerangka dan siluet untuk pemeriksa |
| `web/shaders.js`, `web/main.js` | mesin gambar dan 11 teknik render |
| `web/words.js` | waktu tiap kata (dari `timing.py`) |
| `check.mjs`, `tabrakan.mjs` | gerbang kualitas; menulis `work/bunyi.json` hanya kalau lolos |
| `audio.py`, `mix.py`, `finish.sh` | musik satu tema, efek, campuran, encode, pemeriksaan akhir |
| `stills/`, `referensi/` | intipan dan lembar standar; tidak dibaca kode |

## Sebelas teknik render, dipakai sesuai scene
| No | Teknik | Di mana terasa |
|---|---|---|
| 01 | Procedural Noise | karat besi, kerikil, rumput, batu fondasi, riak sungai |
| 02 | Bump Mapping | pelat geladak, keling, serat kayu meja dan papan |
| 03 | Roughness Map | besi berkarat kusam, cincin dan logam mengilap, tanah basah saat hujan |
| 04 | Ambient Occlusion | celah rangka dan tajuk pohon + SSAO layar; tidak menggelapkan tokoh |
| 05 | Directional Shadow | bayangan rangka menara jatuh di geladak; tepi lembut |
| 06 | Subsurface Scattering | daun, kelopak, kertas |
| 07 | Planar Reflection | permukaan sungai; genangan hanya di scene hujan |
| 08 | Fresnel Rim | permukaan air, tepi logam, tepi tokoh menghadap matahari |
| 09 | Distance Fog | tipis di atas Paris, tebal di debu runtuhan dan hujan |
| 10 | Emissive Bloom | kelip menara malam hari, lampu studio, kilau cincin |
| 11 | ACES Tone Mapping | dunia memakai ACES; tokoh memakai kurva sendiri supaya putihnya bersih |

## Objek kunci: busur panah
Alat olahraga, lalu sandaran saat menikah, dipegang saat ditolak dan ditertawakan, menjadi panji saat orang lain datang, dan terakhir menjadi jawaban: anak panah tepat di tengah.

## Tambahan gambar yang tidak ada di naskah
Busur di upacara, cincin di keling menara, cap "NOT LEGAL", akta yang dilipat menjadi pesawat kertas, acara "LIVE TALK", keling yang ia simpan, dan payung narator adalah bahasa gambar, bukan catatan sejarah. Teman-temannya sengaja tidak diberi nama, dan tidak ada kutipan karangan atas nama Erika.

## Hasil gerbang
```
LOLOS  Potongan keras                     2                          maks 5
LOLOS  Whip pan                           8                          5-8
LOLOS  Dissolve / tembus / sambung        15 / 2 / 0                 tembus min 2
LOLOS  Ekor setelah kata terakhir         6 frame                    maks 15
LOLOS  Dua tokoh berdiri sejajar          1 sesama                   maks 2 shot
LOLOS  Shot dengan aksi seluruh badan     27/28                      min 60%
LOLOS  Shot Erika sebagai pelaku          27/28                      min 60%
LOLOS  Narator terlihat                   26/27                      min 85% shot berwajah
LOLOS  Ukuran gambar berubah >= 1,4x      25/28                      min 70%
LOLOS  Kamera beku                        4.1%                       maks 10%
LOLOS  Pergantian gambar                  28                         24-30 (napas 2-2,5 dtk)
LOLOS  Napas rata-rata per gambar         2.11 dtk                   2,0-2,5
LOLOS  Set / suasana cahaya               10 / 11                    min 5 / 3
LOLOS  Makro / lebar                      5 / 7                      min 4 / 3
LOLOS  Objek kunci (busur panah)          21 shot, 20 arti           min 3 shot, min 3 arti
LOLOS  Ekspresi berbeda                   16                         min 8
LOLOS  Rangkaian ekspresi 3 tahap         15                         min 2
LOLOS  Close-up wajah                     22                         min 3
LOLOS  Kata per subtitle                  2                          maks 2
LOLOS  Suara mulai                        0 frame                    maks 3
LOLOS  Hook frame 0: tangan + busur + risiko busur di luar pagar        ada
LOLOS  Akibat: nama EIFFEL tercap         frame 124, kata took its name 124 sebelum 135 (4,5 dtk)
LOLOS  Peristiwa bunyi                    49, dari benda 78%         36-54 (35-50 per 57 dtk), benda min 70%
LOLOS  Bunyi kontak diuji jarak           49 dihitung, 0 dilihat     min 20 dihitung
LOLOS  Sudut kamera di menara (utama)     15                         min 8
LOLOS  Teknik render terpasang            11/11, pantulan 5 shot     11
LOLOS  Banner                             2.4 dtk                    maks 2,5 dtk
LOLOS  Tabrakan, semua frame              0 dari 52847 pasangan      0 (1984 frame)
1776 frame, 7477 posisi tokoh, 0 temuan
```
