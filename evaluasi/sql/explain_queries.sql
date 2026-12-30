-- Empat query ukur untuk analisis performa (dijalankan pada db_umkm_bench)
USE db_umkm_bench;

SELECT 'Q1 PENCARIAN NAMA PRODUK (LIKE, sebelum FULLTEXT)' AS label;
EXPLAIN SELECT id_produk, nama_produk, harga, stok FROM produk
WHERE nama_produk LIKE '%Kopi%' ORDER BY harga LIMIT 20;
EXPLAIN ANALYZE SELECT id_produk, nama_produk, harga, stok FROM produk
WHERE nama_produk LIKE '%Kopi%' ORDER BY harga LIMIT 20;

SELECT 'Q1b PENCARIAN NAMA PRODUK (MATCH AGAINST, sesudah FULLTEXT)' AS label;
EXPLAIN SELECT id_produk, nama_produk, harga, stok FROM produk
WHERE MATCH(nama_produk) AGAINST('Kopi' IN NATURAL LANGUAGE MODE) ORDER BY harga LIMIT 20;
EXPLAIN ANALYZE SELECT id_produk, nama_produk, harga, stok FROM produk
WHERE MATCH(nama_produk) AGAINST('Kopi' IN NATURAL LANGUAGE MODE) ORDER BY harga LIMIT 20;

SELECT 'Q2 KATEGORI + URUT HARGA' AS label;
EXPLAIN SELECT id_produk, kode_produk, nama_produk, harga, stok FROM produk
WHERE id_kategori = 2 AND stok > 0 ORDER BY harga ASC LIMIT 20;
EXPLAIN ANALYZE SELECT id_produk, kode_produk, nama_produk, harga, stok FROM produk
WHERE id_kategori = 2 AND stok > 0 ORDER BY harga ASC LIMIT 20;

SELECT 'Q3 STATUS + PERIODE PESANAN' AS label;
EXPLAIN SELECT id_pesanan, nomor_pesanan, total_harga FROM pesanan
WHERE status = 'Diproses' AND tanggal_pesanan >= '2026-09-01'
ORDER BY tanggal_pesanan DESC LIMIT 20;
EXPLAIN ANALYZE SELECT id_pesanan, nomor_pesanan, total_harga FROM pesanan
WHERE status = 'Diproses' AND tanggal_pesanan >= '2026-09-01'
ORDER BY tanggal_pesanan DESC LIMIT 20;

SELECT 'Q4 REKAP TERJUAL PER PRODUK' AS label;
EXPLAIN SELECT id_produk, SUM(jumlah) AS terjual FROM detail_pesanan
GROUP BY id_produk;
EXPLAIN ANALYZE SELECT id_produk, SUM(jumlah) AS terjual FROM detail_pesanan
GROUP BY id_produk;
