-- Data skala besar untuk pengukuran performa (skema identik dengan baseline v1)
-- Dijalankan oleh root. Tidak menambah indeks baru agar baseline benar-benar "sebelum".
SET SESSION cte_max_recursion_depth = 200000;

DROP DATABASE IF EXISTS db_umkm_bench;
CREATE DATABASE db_umkm_bench CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE db_umkm_bench;

CREATE TABLE kategori (
    id_kategori INT AUTO_INCREMENT PRIMARY KEY,
    nama_kategori VARCHAR(50) NOT NULL UNIQUE
) ENGINE=InnoDB;

CREATE TABLE pelanggan (
    id_pelanggan INT AUTO_INCREMENT PRIMARY KEY,
    nama VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    no_hp VARCHAR(20) NOT NULL,
    alamat VARCHAR(200) NOT NULL,
    dibuat_pada TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE produk (
    id_produk INT AUTO_INCREMENT PRIMARY KEY,
    kode_produk VARCHAR(20) NOT NULL UNIQUE,
    nama_produk VARCHAR(100) NOT NULL,
    id_kategori INT NOT NULL,
    harga DECIMAL(12,2) NOT NULL CHECK (harga > 0),
    stok INT NOT NULL DEFAULT 0 CHECK (stok >= 0),
    aktif TINYINT(1) NOT NULL DEFAULT 1,
    CONSTRAINT fk_produk_kategori FOREIGN KEY (id_kategori) REFERENCES kategori (id_kategori),
    INDEX idx_produk_kategori (id_kategori)
) ENGINE=InnoDB;

CREATE TABLE pesanan (
    id_pesanan INT AUTO_INCREMENT PRIMARY KEY,
    nomor_pesanan VARCHAR(30) NOT NULL UNIQUE,
    id_pelanggan INT NOT NULL,
    tanggal_pesanan DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status ENUM('Diproses','Dikirim','Selesai','Dibatalkan') NOT NULL DEFAULT 'Diproses',
    total_harga DECIMAL(12,2) NOT NULL DEFAULT 0.00,
    catatan VARCHAR(255) NULL,
    CONSTRAINT fk_pesanan_pelanggan FOREIGN KEY (id_pelanggan) REFERENCES pelanggan (id_pelanggan),
    INDEX idx_pesanan_pelanggan (id_pelanggan),
    INDEX idx_pesanan_status (status)
) ENGINE=InnoDB;

CREATE TABLE detail_pesanan (
    id_detail INT AUTO_INCREMENT PRIMARY KEY,
    id_pesanan INT NOT NULL,
    id_produk INT NOT NULL,
    jumlah INT NOT NULL CHECK (jumlah > 0),
    harga_satuan DECIMAL(12,2) NOT NULL,
    subtotal DECIMAL(12,2) NOT NULL,
    CONSTRAINT fk_detail_pesanan FOREIGN KEY (id_pesanan) REFERENCES pesanan (id_pesanan) ON DELETE CASCADE,
    CONSTRAINT fk_detail_produk FOREIGN KEY (id_produk) REFERENCES produk (id_produk),
    UNIQUE KEY uq_detail_pesanan_produk (id_pesanan, id_produk),
    INDEX idx_detail_produk (id_produk)
) ENGINE=InnoDB;

INSERT INTO kategori (nama_kategori) VALUES
('Makanan Ringan'),('Minuman'),('Kerajinan'),('Pakaian');

INSERT INTO pelanggan (id_pelanggan, nama, email, no_hp, alamat)
WITH RECURSIVE seq AS (
    SELECT 1 AS n UNION ALL SELECT n + 1 FROM seq WHERE n < 20000
)
SELECT n, CONCAT('Pelanggan ', n), CONCAT('bench', n, '@contoh.id'),
       CONCAT('0812', LPAD(n, 8, '0')), CONCAT('Jl. Contoh No. ', n, ', Gresik')
FROM seq;

INSERT INTO produk (id_produk, kode_produk, nama_produk, id_kategori, harga, stok, aktif)
WITH RECURSIVE seq AS (
    SELECT 1 AS n UNION ALL SELECT n + 1 FROM seq WHERE n < 50000
)
SELECT n, CONCAT('BNC-', LPAD(n, 6, '0')),
       CASE WHEN n % 5 = 0 THEN CONCAT('Kopi Robusta Gresik Seri ', n)
            WHEN n % 5 = 1 THEN CONCAT('Keripik Singkong Balado Seri ', n)
            WHEN n % 5 = 2 THEN CONCAT('Teh Melati Kering Seri ', n)
            WHEN n % 5 = 3 THEN CONCAT('Tas Anyaman Bambu Seri ', n)
            ELSE CONCAT('Kaos Sablon Batik Seri ', n) END,
       (n % 4) + 1,
       (10000 + (n % 190) * 1000),
       n % 60,
       1
FROM seq;

INSERT INTO pesanan (id_pesanan, nomor_pesanan, id_pelanggan, tanggal_pesanan, status, total_harga)
WITH RECURSIVE seq AS (
    SELECT 1 AS n UNION ALL SELECT n + 1 FROM seq WHERE n < 80000
)
SELECT n, CONCAT('BORD-', LPAD(n, 8, '0')), (n % 20000) + 1,
       DATE_ADD('2026-01-01', INTERVAL (n % 300) DAY),
       ELT((n % 4) + 1, 'Diproses','Dikirim','Selesai','Dibatalkan'),
       (n % 50) * 10000 + 25000
FROM seq;

INSERT INTO detail_pesanan (id_pesanan, id_produk, jumlah, harga_satuan, subtotal)
WITH RECURSIVE seq AS (
    SELECT 1 AS n UNION ALL SELECT n + 1 FROM seq WHERE n < 160000
)
SELECT (n + 1) DIV 2,
       ((n * 7) % 50000) + 1,
       (n % 3) + 1,
       25000,
       ((n % 3) + 1) * 25000
FROM seq;

ANALYZE TABLE kategori, pelanggan, produk, pesanan, detail_pesanan;

SELECT 'kategori' AS tabel, COUNT(*) AS baris FROM kategori
UNION ALL SELECT 'pelanggan', COUNT(*) FROM pelanggan
UNION ALL SELECT 'produk', COUNT(*) FROM produk
UNION ALL SELECT 'pesanan', COUNT(*) FROM pesanan
UNION ALL SELECT 'detail_pesanan', COUNT(*) FROM detail_pesanan;
