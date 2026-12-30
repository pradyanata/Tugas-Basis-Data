-- Data awal Toko Online UMKM (Kasus 3)
USE db_umkm_kasus3;

INSERT INTO kategori (nama_kategori) VALUES
('Makanan Ringan'),
('Minuman'),
('Kerajinan'),
('Pakaian');

INSERT INTO pelanggan (nama, email, no_hp, alamat) VALUES
('Rina Wulandari', 'rina@contoh.id', '081230001111', 'Jl. Pahlawan No. 12, Gresik'),
('Bagas Pratama',  'bagas@contoh.id', '081230002222', 'Jl. Kembang No. 7, Gresik'),
('Siti Rahmawati', 'siti@contoh.id', '081230003333', 'Perumahan Bumi Indah Blok C4, Sidoarjo'),
('Fajar Nugroho',  'fajar@contoh.id', '081230004444', 'Jl. Raya Kebomas No. 45, Gresik');

INSERT INTO produk (kode_produk, nama_produk, id_kategori, harga, stok, aktif) VALUES
('UMK-001', 'Keripik Singkong Balado 250g', 1, 22000.00, 38, 1),
('UMK-002', 'Rempeyek Kacang Kemasan 200g', 1, 18000.00, 35, 1),
('UMK-003', 'Kopi Robusta Gresik 200g',     2, 45000.00, 19, 1),
('UMK-004', 'Teh Melati Kering 100g',       2, 25000.00, 25, 1),
('UMK-005', 'Tas Anyaman Bambu',            3, 85000.00, 12, 1),
('UMK-006', 'Kaos Sablon Batik Gresik',     4, 95000.00, 15, 1),
('UMK-007', 'Gantungan Kunci Kayu',         3, 15000.00,  2, 1);

-- Satu pesanan contoh agar relasi detail_pesanan tidak kosong saat demo
INSERT INTO pesanan (nomor_pesanan, id_pelanggan, status, total_harga, catatan)
VALUES ('ORD-2026-0001', 1, 'Selesai', 89000.00, 'Kirim lewat kurir lokal');

INSERT INTO detail_pesanan (id_pesanan, id_produk, jumlah, harga_satuan, subtotal) VALUES
(1, 1, 2, 22000.00, 44000.00),
(1, 3, 1, 45000.00, 45000.00);

ANALYZE TABLE kategori, pelanggan, produk, pesanan, detail_pesanan;
