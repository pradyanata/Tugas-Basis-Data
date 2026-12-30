-- ============================================================
-- Pertemuan 13 - Integrasi MySQL dengan Aplikasi (PjBL)
-- Kasus 3: Toko Online UMKM
-- Nama: Satria Pradyanata Lucky Passa | NIM: 230602009
-- DDL turunan ERD + user khusus aplikasi (dijalankan oleh root)
-- ============================================================

DROP DATABASE IF EXISTS db_umkm_kasus3;
CREATE DATABASE db_umkm_kasus3
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_0900_ai_ci;
USE db_umkm_kasus3;

-- 1. Induk kategori produk
CREATE TABLE kategori (
    id_kategori  INT AUTO_INCREMENT PRIMARY KEY,
    nama_kategori VARCHAR(50) NOT NULL UNIQUE
) ENGINE=InnoDB;

-- 2. Data pelanggan
CREATE TABLE pelanggan (
    id_pelanggan INT AUTO_INCREMENT PRIMARY KEY,
    nama         VARCHAR(100) NOT NULL,
    email        VARCHAR(120) NOT NULL UNIQUE,
    no_hp        VARCHAR(20)  NOT NULL,
    alamat       VARCHAR(200) NOT NULL,
    dibuat_pada  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 3. Katalog produk (stok dikunci saat checkout)
CREATE TABLE produk (
    id_produk    INT AUTO_INCREMENT PRIMARY KEY,
    kode_produk  VARCHAR(20) NOT NULL UNIQUE,
    nama_produk  VARCHAR(100) NOT NULL,
    id_kategori  INT NOT NULL,
    harga        DECIMAL(12,2) NOT NULL CHECK (harga > 0),
    stok         INT NOT NULL DEFAULT 0 CHECK (stok >= 0),
    aktif        TINYINT(1) NOT NULL DEFAULT 1,
    CONSTRAINT fk_produk_kategori
        FOREIGN KEY (id_kategori) REFERENCES kategori (id_kategori)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_produk_kategori (id_kategori)
) ENGINE=InnoDB;

-- 4. Header pesanan
CREATE TABLE pesanan (
    id_pesanan     INT AUTO_INCREMENT PRIMARY KEY,
    nomor_pesanan  VARCHAR(30) NOT NULL UNIQUE,
    id_pelanggan   INT NOT NULL,
    tanggal_pesanan DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status         ENUM('Diproses','Dikirim','Selesai','Dibatalkan') NOT NULL DEFAULT 'Diproses',
    total_harga    DECIMAL(12,2) NOT NULL DEFAULT 0.00 CHECK (total_harga >= 0),
    catatan        VARCHAR(255) NULL,
    CONSTRAINT fk_pesanan_pelanggan
        FOREIGN KEY (id_pelanggan) REFERENCES pelanggan (id_pelanggan)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_pesanan_pelanggan (id_pelanggan),
    INDEX idx_pesanan_status (status)
) ENGINE=InnoDB;

-- 5. Item pesanan; harga_satuan disalin saat checkout agar tidak berubah
--    bila harga katalog belakangan diedit
CREATE TABLE detail_pesanan (
    id_detail    INT AUTO_INCREMENT PRIMARY KEY,
    id_pesanan   INT NOT NULL,
    id_produk    INT NOT NULL,
    jumlah       INT NOT NULL CHECK (jumlah > 0),
    harga_satuan DECIMAL(12,2) NOT NULL CHECK (harga_satuan > 0),
    subtotal     DECIMAL(12,2) NOT NULL CHECK (subtotal >= 0),
    CONSTRAINT fk_detail_pesanan
        FOREIGN KEY (id_pesanan) REFERENCES pesanan (id_pesanan)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_detail_produk
        FOREIGN KEY (id_produk) REFERENCES produk (id_produk)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    UNIQUE KEY uq_detail_pesanan_produk (id_pesanan, id_produk),
    INDEX idx_detail_produk (id_produk)
) ENGINE=InnoDB;

-- User khusus aplikasi: hanya DML pada database ini, tidak boleh DDL/GRANT
DROP USER IF EXISTS 'app_umkm'@'127.0.0.1';
-- Ganti placeholder ini secara lokal sebelum menjalankan; samakan dengan .env.
CREATE USER 'app_umkm'@'127.0.0.1' IDENTIFIED BY 'GANTI_PASSWORD_LOKAL';
GRANT SELECT, INSERT, UPDATE, DELETE ON db_umkm_kasus3.* TO 'app_umkm'@'127.0.0.1';
FLUSH PRIVILEGES;

-- Bukti hak akses
SHOW GRANTS FOR 'app_umkm'@'127.0.0.1';
