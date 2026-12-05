# Strategi — Draw the Cutest Puppy

## Kriteria judge (berurutan)
1. Anak anjing lucu hasil kode — gambar harus langsung terbaca sebagai anak anjing yang digambar program, bukan foto/artwork lain.
2. Kelucuan pandangan pertama ("aww" instan) — ini penentu utama di pairwise judging.
3. Craft — komposisi, warna, detail.
4. Originalitas — sentuhan khas, bukan gambar anjing generik.
5. Tema — jelas masuk brief anak anjing lucu.

## Komposisi
- Wajah BESAR di tengah frame (kepala memenuhi ~62% lebar gambar), mata di garis tengah atas — pandangan pertama langsung jatuh ke mata.
- Mata sangat besar (r=80 dari 1024) dengan highlight putih ganda: mata adalah sumber "aww" utama, jadi dibuat paling kontras (cokelat gelap vs bulu krem terang).
- Telinga panjang terkulai di kedua sisi kepala memberi siluet anak anjing yang langsung dikenali, plus patch cokelat madu di atas mata kanan sebagai ciri khas.
- Hidung kecil gelap + mulut melengkung + lidah pink kecil menjulur: ekspresi gembira yang hangat.
- Pipi merona, bandana merah lembut dengan hati putih (aksesori khas = originalitas), dua kaki depan kecil di bawah, bayangan lembut — lengkap tapi tidak ramai.
- Latar gradien vertikal krem-persik + glow lembut di belakang kepala + hanya beberapa hati dan jejak kaki samar di tepi: fokus tetap di wajah, tidak ada gangguan visual.

## Palet
Hangat dan lembut: bulu krem (250,234,203), telinga/patch cokelat madu (196,138,76), aksen pink (lidah, pipi), bandana merah lembut (224,84,90) sebagai satu-satunya warna jenuh kuat — kontras terkontrol yang menarik mata ke leher/wajah, bukan ke latar.

## Kenapa gambar ini menang
- Kriteria 1 langsung terpenuhi: siluet anjing (telinga terkulai + moncong + kaki) terbaca dalam <1 detik.
- Kriteria 2: mata raksasa berkilau + lidah menjulur adalah dua pemicu "aww" paling kuat pada gambar anak anjing kartun.
- Kriteria 3: tepi halus lewat supersampling 2x + box downsample (anti-aliasing nyata), palet konsisten, detail seimbang (highlight mata, garis jari kaki, simpul bandana, jambul).
- Kriteria 4: patch mata asimetris + bandana hati memberi identitas, bukan sekadar wajah anjing generik.
- Kriteria 5: tanpa teks di dalam gambar — kelucuan ditunjukkan, bukan dijelaskan (sesuai brief judge).

## Verifikasi lokal
- `MAKEFUN_OUTPUT_DIR=/tmp/pup1 python3 main.py` dan `/tmp/pup2`: dua run menghasilkan sha256 identik `b9dfcb617da10b9a7886555c81320f2d7aea0ef7213fb9637538a5309d27c870` (deterministik).
- PNG valid, 1024×1024, 23.570 byte (≤ 1.048.576).
- Runtime ~3,3 detik per run (jauh di bawah batas 60 detik).
- Sampling piksel: mata (58,34,24), hidung (74,46,36), patch (196,138,76), bandana (224,84,90) — semua sesuai palet; variasi warna nyata (bukan gambar kosong).
- Gambar dilihat langsung dan diperbaiki: revisi pertama menemukan bug `fill_span` (hanya mengisi setengah baris supersample sehingga warna tercuci); setelah perbaikan warna solid dan gambar terlihat seperti anak anjing lucu. Hidung dibuat lebih bulat, jambul dipertegas.
