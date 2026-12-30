-- Perbaikan performa berbasis hasil EXPLAIN ANALYZE (dijalankan oleh root)
USE db_umkm_bench;

-- Q1: LIKE '%Kopi%' tidak bisa memakai B-Tree prefix -> FULLTEXT
ALTER TABLE produk ADD FULLTEXT INDEX ft_produk_nama (nama_produk);

-- Q2: daun terurut berdasarkan harga di dalam tiap kategori, menghindari filesort
CREATE INDEX idx_produk_kat_harga ON produk (id_kategori, harga);

-- Q3: status (equality) di depan, tanggal terurut di belakang
CREATE INDEX idx_pesanan_status_tgl ON pesanan (status, tanggal_pesanan DESC);

-- Q4: covering index agar GROUP BY selesai dari index tanpa menyentuh tabel
CREATE INDEX idx_detail_produk_jumlah ON detail_pesanan (id_produk, jumlah);

ANALYZE TABLE produk, pesanan, detail_pesanan;
SHOW INDEX FROM produk;
