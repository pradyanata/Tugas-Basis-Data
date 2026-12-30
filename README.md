# Tugas-Basis-Data

## Toko Online UMKM — PjBL mandiri

[Repositori GitHub](https://github.com/pradyanata/Tugas-Basis-Data) · [Riwayat commit](https://github.com/pradyanata/Tugas-Basis-Data/commits/main/)

```bash
git clone https://github.com/pradyanata/Tugas-Basis-Data.git
cd Tugas-Basis-Data
```

Satria Pradyanata Lucky Passa · 230602009 · Basis Data.

Flask dan MySQL, lima tabel InnoDB, empat foreign key, 17 operasi HTTP,
serta checkout yang mengubah stok dan pesanan dalam satu transaksi.

## Menjalankan di Windows

Lingkungan yang diuji: Python 3.12.10, Flask 3.1.3, MySQL 8.4.9,
mysql-connector-python 26.10.0. MySQL lokal pada pengujian memakai port 3307.

1. Buat virtual environment dan pasang dependensi:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Salin `.env.example` menjadi `.env`. Isi host, port, user, password,
   dan `DB_NAME=db_umkm_kasus3`.
3. Pada salinan di luar repositori dari `sql/schema.sql`, ganti `GANTI_PASSWORD_LOKAL`
   dengan kata sandi yang sama dengan `.env`. Jalankan melalui MySQL client
   sebagai admin. Schema membangun ulang **database latihan**:
   ```
   mysql -u root -p -h 127.0.0.1 -P 3307
   SOURCE C:/Temp/schema_lokal.sql;  -- sesuaikan lokasi salinan pribadi
   SOURCE sql/seed.sql;
   SOURCE sql/migration_002.sql;
   ```
   Migration dijalankan sekali. Jangan commit SQL yang sudah diisi
   kata sandi lokal; kembalikan placeholder sebelum staging.
4. Jalankan aplikasi:
   ```
   python app.py
   ```
5. Uji pada database latihan dengan seed:
   ```
   python -m pytest -q tests/test_api.py
   ```
   Tes checkout mengubah stok. Seed tidak menghapus data lama;
   untuk uji dari awal bangun ulang schema terlebih dahulu.

## Cara demo

Impor `postman_collection.json` ke Postman, gunakan
`http://127.0.0.1:5000`. Coba health, GET katalog, POST pelanggan,
PUT pelanggan, DELETE pelanggan, dan POST checkout.

Contoh checkout:
```json
{"id_pelanggan":2,"items":[{"id_produk":1,"jumlah":2},{"id_produk":7,"jumlah":1}]}
```

Dengan seed awal, totalnya Rp59.000. Untuk kegagalan stok, minta 999 unit
produk 7. Stok serta jumlah pesanan harus tidak berubah. Bukti kegagalan
di tengah penulisan juga tersedia di `evaluasi/hasil/Demo_API.json`:
trigger sementara menolak detail produk 7 lalu dihapus setelah uji.
Video menampilkan ulang bukti HTTP, bukan rekaman klik langsung.

## Struktur

- `app.py`: validasi, 17 operasi HTTP, transaksi checkout.
- `db.py`: pool lima koneksi, `.env`, charset utf8mb4, konversi JSON.
- `sql/schema.sql`, `seed.sql`: rancangan dan data latihan.
- `sql/migration_002.sql`: tiga indeks hasil evaluasi.
- `openapi.yaml`: kontrak API 3.0.3.
- `postman_collection.json`: 17 request siap impor.
- `tests/test_api.py`: tujuh tes fungsional.
- `evaluasi/sql/`: data sintetis, query EXPLAIN, indeks eksperimen.
- `evaluasi/hasil/`: bukti sebelum/sesudah dan hasil uji akhir.

## Operasi HTTP

| Path | Metode |
| --- | --- |
| `/api/health` | GET |
| `/api/kategori` | GET, POST |
| `/api/pelanggan` | GET, POST |
| `/api/pelanggan/{id}` | GET, PUT, DELETE |
| `/api/produk` | GET, POST |
| `/api/produk/{id}` | GET, PUT, DELETE |
| `/api/pesanan` | GET |
| `/api/pesanan/{id}` | GET |
| `/api/pesanan/{id}/status` | PATCH |
| `/api/checkout` | POST |

Pencarian produk memakai `?q=` (substring LIKE), filter kategori `?kategori=`.
Daftar produk dan pesanan dibatasi 100 baris. Pelanggan belum dipaginasi.
Checkout dibatasi 20 item mentah; jumlah gabungan per produk maksimal 1000.
Detail pesanan mempertahankan harga saat transaksi.

## Mengulang evaluasi

Gunakan database benchmark terpisah, bukan data produksi.
`bench_setup.sql` membangun ulang `db_umkm_bench` dengan 50.000 produk,
80.000 pesanan dan 160.000 detail. Admin perlu memberi akun aplikasi hak DML
pada database benchmark. Arahkan `.env` ke database itu dan mulai ulang Flask.

Runner `evaluasi/jalankan_evaluasi.py after` merekam kondisi versi terakhir.
Mode `before` tidak mengembalikan kode aplikasi ke versi lama secara otomatis.
Untuk mereproduksi baseline, gunakan kode versi awal sebelum perbaikan (arsip lokal) dan database benchmark
tanpa indeks tambahan. Berkas bukti awal yang disertakan adalah catatan
pengukuran saat versi itu benar-benar berjalan.

Query `explain_queries.sql` saat ini memuat eksperimen FULLTEXT, sehingga
jalankan `optimasi_index.sql` dahulu untuk fase sesudah. Pada baseline,
jalankan Q1 LIKE, Q2, Q3 dan Q4 tanpa blok Q1b MATCH.
FULLTEXT hanya eksperimen; API akhir tetap LIKE karena semantik berbeda
dan hasil pengukuran belum menunjukkan keuntungan konsisten.

Indeks benchmark membantu query laporan Q2–Q4; indeks tersebut tidak
otomatis mempercepat endpoint pencarian. Angka EXPLAIN adalah pengamatan
lokal dengan cache tidak dikontrol. Lima belas request berurutan bukan
uji beban banyak client.

## Catatan keamanan dan batas evaluasi

Query berparameter; akun aplikasi hanya DML; `.env` diabaikan Git.
Gunakan kata sandi khusus pada salinan SQL di luar repositori. Jangan unggah `.env` atau salinan SQL pribadi.

Validasi panjang dan batas item diperbaiki; pesan error DB dipetakan ke
pesan umum. Belum ada autentikasi/otorisasi pengguna, rate limiting,
uji konkurensi, maupun deployment produksi. Perhitungan uang masih
menggunakan float di aplikasi; penggunaan Decimal menyeluruh direkomendasikan.

## Kontribusi dan pengumpulan

Pengerjaan mandiri: rancangan, integrasi, evaluasi, dan dokumentasi
dicatat atas satu mahasiswa. Tidak ada pembagian anggota kelompok fiktif.
Penyesuaian aspek kerja sama pada rubrik perlu dikonfirmasi ke dosen.

