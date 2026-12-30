-- Jalankan sekali sesudah schema.sql dan seed.sql.
USE db_umkm_kasus3;
CREATE INDEX idx_produk_kat_harga ON produk (id_kategori, harga);
CREATE INDEX idx_pesanan_status_tgl ON pesanan (status, tanggal_pesanan DESC);
CREATE INDEX idx_detail_produk_jumlah ON detail_pesanan (id_produk, jumlah);
ANALYZE TABLE produk, pesanan, detail_pesanan;
-- FULLTEXT hanya eksperimen di db_umkm_bench: bukan pengganti LIKE pada API.
