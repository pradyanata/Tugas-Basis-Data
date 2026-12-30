# Naskah presentasi 20 menit

Narasi sintetis; draf untuk ditinjau pemilik tugas. Setiap slide berdurasi 100 detik.

## 00:00 — 01:40 | Kasus dan tujuan

Assalamualaikum warahmatullahi wabarakatuh. Saya Satria Pradyanata Lucky Passa, dengan nomor induk mahasiswa dua tiga nol enam nol dua nol nol sembilan. Pada presentasi ini saya menjelaskan proyek integrasi MySQL dan aplikasi Python untuk toko online UMKM. Proyek ini saya kerjakan secara mandiri, mulai dari rancangan tabel, implementasi aplikasi, pengujian, sampai dokumentasi.

Kasus yang dipilih adalah toko online dengan kebutuhan sederhana: menyimpan produk, mencatat pelanggan, dan menerima pesanan. Masalah utamanya bukan sekadar menampilkan katalog. Ketika pelanggan membeli beberapa produk, stok dan catatan pesanan harus berubah sebagai satu kesatuan. Jangan sampai stok sudah berkurang, tetapi pesanan gagal dicatat. Sebaliknya, pesanan juga tidak boleh berhasil ketika barang sebenarnya tidak tersedia.

Urutan pembahasan mengikuti alur yang diberikan dosen. Saya mulai dari rancangan basis data, kemudian arsitektur dan demo API. Setelah itu saya membahas temuan keamanan, hasil interoperabilitas, dan pengukuran performa sebelum serta sesudah perbaikan. Bagian terakhir berisi refleksi dan rekomendasi.

Seluruh angka yang dibahas berasal dari pengujian lokal. Data skala besar digunakan khusus untuk eksperimen performa, bukan dianggap sebagai pelanggan sungguhan. Presentasi ini memakai narasi sintetis untuk membacakan naskah. Pada bagian demo, layar menampilkan ulang request dan respons yang direkam dari API, sehingga penonton bisa mencocokkannya dengan berkas bukti.

## 01:40 — 03:20 | Lima tabel, empat relasi

Rancangan terdiri atas lima tabel. Tabel kategori menjadi induk pengelompokan produk. Setiap produk memiliki kode unik, nama, harga, stok, serta rujukan kategori. Tabel pelanggan menyimpan identitas pembeli. Satu pelanggan dapat mempunyai beberapa pesanan, sehingga relasinya satu ke banyak.

Pesanan dipisahkan menjadi header dan detail. Header menyimpan pelanggan, tanggal, status, dan total. Detail menyimpan produk yang dibeli, jumlah, harga satuan, serta subtotal. Pemisahan ini membuat satu pesanan dapat memuat lebih dari satu produk tanpa harus menambah kolom produk satu, produk dua, dan seterusnya. Hubungan banyak ke banyak antara produk dan pesanan diselesaikan melalui tabel detail.

Harga satuan disalin ketika checkout dilakukan. Tujuannya menjaga nilai historis pembelian. Jika harga katalog berubah besok, transaksi hari ini tetap menunjukkan harga ketika pelanggan membeli. Kombinasi nomor pesanan dan produk pada detail juga dibuat unik agar satu produk tidak tercatat dua kali pada pesanan yang sama.

Foreign key menjaga agar rujukan tidak mengarah ke data yang tidak ada. Produk yang sudah dipakai transaksi tidak dapat dihapus begitu saja. Constraint check mencegah stok negatif dan jumlah barang yang tidak masuk akal. Seluruh tabel menggunakan InnoDB agar transaksi dan penguncian baris dapat digunakan. Diagram pada layar merangkum empat relasi tersebut; DDL lengkap tersedia dalam folder SQL.

## 03:20 — 05:00 | Dari HTTP ke MySQL

Alur aplikasi dimulai dari client yang mengirim permintaan HTTP. Client bisa berupa Postman, curl, atau program Python. Flask menerima permintaan, memeriksa isian, mengambil koneksi dari pool, lalu menjalankan query ke MySQL. Hasil query dikonversi menjadi JSON sebelum dikirim kembali.

Saya memakai lima koneksi dalam pool. Koneksi yang selesai digunakan dikembalikan melalui blok finally. Dengan pola ini, aplikasi tidak perlu membuat koneksi baru pada setiap permintaan. Namun pool bukan jaminan aplikasi sanggup menampung semua beban. Jumlah koneksi tetap perlu disesuaikan dengan kapasitas server dan pola penggunaan.

Konfigurasi host, port, nama database, pengguna, dan kata sandi dibaca dari berkas environment. Berkas lokal tersebut diabaikan oleh Git. Aplikasi menggunakan akun khusus dengan hak baca, tambah, ubah, dan hapus pada database yang ditentukan, bukan akun root.

Ada tujuh belas operasi HTTP setelah metode dan path dihitung satu per satu. Angka ini memperbaiki penghitungan awal yang menyebut enam belas. Dokumentasi OpenAPI dibandingkan dengan daftar rute Flask dan jumlahnya cocok.

Kode dua ratus berarti permintaan baca atau perubahan berhasil. Dua ratus satu menunjukkan data baru dibuat, sedangkan dua ratus empat digunakan ketika penghapusan berhasil tanpa isi respons. Kesalahan input memperoleh empat ratus, data tidak ditemukan empat ratus empat, dan konflik data atau stok memperoleh empat ratus sembilan.

## 05:00 — 06:40 | Demo CRUD dan checkout

Pada bagian ini saya menampilkan ulang hasil demo yang direkam dari server lokal. Permintaan pertama memeriksa kesehatan koneksi. Setelah itu pencarian produk dengan kata Kopi menghasilkan produk Kopi Robusta Gresik. Ini menunjukkan bahwa request diterima aplikasi dan datanya benar-benar dibaca dari MySQL.

Berikutnya saya menambahkan pelanggan demo. Server mengembalikan kode dua ratus satu dan identitas pelanggan yang baru dibuat. Nama pelanggan lalu diubah melalui metode PUT. Terakhir, pelanggan demo dihapus dan server mengembalikan dua ratus empat. Urutan ini menunjukkan operasi tambah, baca, ubah, dan hapus dalam satu alur yang bisa diulang.

Untuk checkout, pelanggan membeli dua unit produk pertama dan satu unit produk ketujuh. Totalnya lima puluh sembilan ribu rupiah. Stok pertama berubah dari tiga puluh delapan menjadi tiga puluh enam, sedangkan stok ketujuh berubah dari dua menjadi satu. Jumlah pesanan bertambah dari satu menjadi dua, dan jumlah detail dari dua menjadi empat.

Saya kemudian memasang trigger sementara yang menolak penulisan detail produk ketujuh. Dalam transaksi ini perubahan pada produk pertama sudah sempat dilakukan. Respons akhirnya empat ratus sembilan. Setelah rollback, stok, jumlah pesanan, dan detail sama persis dengan kondisi sebelum percobaan gagal. Trigger langsung dihapus setelah pengujian. Jadi yang dibuktikan bukan hanya penolakan input di awal, melainkan pembatalan perubahan yang sudah berjalan di tengah transaksi.

## 06:40 — 08:20 | Temuan keamanan

Evaluasi keamanan dimulai dengan membedakan perlindungan yang sudah ada dari kelemahan yang benar-benar ditemukan. Query aplikasi menggunakan parameter, sehingga teks masukan tidak digabung langsung menjadi perintah SQL. Beberapa input yang menyerupai injeksi diuji pada pencarian produk. Hasilnya kosong, dan jumlah produk pada database benchmark tetap lima puluh ribu.

Temuan nyata muncul pada pesan kesalahan. Ketika catatan checkout berisi tiga ratus karakter, versi awal meneruskan pesan MySQL yang menyebut nama kolom dan posisi baris. Bagi pengguna, detail itu tidak diperlukan. Bagi pihak yang ingin mempelajari struktur internal aplikasi, pesan tersebut justru memberikan informasi tambahan.

Temuan berikutnya berkaitan dengan pembatasan ukuran daftar item. Aplikasi menggabungkan produk yang sama sebelum memproses stok. Jika batas hanya diperiksa setelah penggabungan, enam puluh item yang semuanya merujuk ke produk yang sama akan terlihat sebagai satu item. Karena itu batas perlu diperiksa pada daftar mentah sebelum penggabungan.

Hak akses juga diuji secara langsung. Akun aplikasi mencoba menjalankan perintah membuat dan menghapus tabel. MySQL menolaknya dengan kode seribu seratus empat puluh dua. Pengujian ini membuktikan pembatasan hak DDL pada akun tersebut. Namun hasil ini tidak berarti seluruh keamanan aplikasi sudah selesai. Autentikasi pengguna dan pembatasan akses per peran masih menjadi pekerjaan lanjutan sebelum penggunaan publik.

## 08:20 — 10:00 | Perbaikan dan uji ulang

Perbaikan pertama adalah memvalidasi panjang catatan sebelum transaksi dimulai. Batasnya dua ratus lima puluh lima karakter, sesuai kolom database. Saya juga menyamakan batas nama pelanggan dan nomor telepon dengan DDL agar aplikasi tidak mengizinkan nilai yang nantinya ditolak database.

Perbaikan kedua adalah membatasi daftar checkout menjadi maksimal dua puluh item mentah. Pemeriksaan dilakukan sebelum produk yang sama digabungkan. Dengan begitu, permintaan berisi enam puluh item ditolak sebagai input tidak valid, bukan diteruskan sampai pemeriksaan stok. Jumlah unit untuk setiap produk juga dibatasi.

Pesan kesalahan database diterjemahkan menjadi pesan umum. Nama tabel, nama kolom internal, dan detail teknis tidak diteruskan begitu saja kepada client. Respons ditambah header nosniff dan no-store. Header ini membantu perilaku client, tetapi tidak menggantikan autentikasi, otorisasi, atau konfigurasi transport yang aman.

Sesudah perbaikan, pengujian diulang pada proses Flask yang baru agar kode yang diuji benar-benar versi terakhir. Catatan terlalu panjang ditolak tanpa pesan internal database. Permintaan enam puluh item juga ditolak lebih awal. Tujuh tes fungsional tetap lulus, termasuk CRUD dan transaksi.

Ada satu catatan dokumentasi yang penting: commit awal memuat kata sandi contoh di SQL. Versi akhir menggantinya dengan placeholder, tetapi riwayat lama tetap perlu diperhatikan. Jangan menganggap penambahan gitignore otomatis membersihkan semua riwayat. Untuk publikasi, gunakan kredensial baru dan jangan unggah berkas environment lokal.

## 10:00 — 11:40 | Interoperabilitas terukur

Interoperabilitas berarti beberapa komponen bisa bertukar data dengan makna yang tetap konsisten. Pada proyek ini komponen utamanya adalah Python, Flask, driver MySQL, server database, dan client HTTP. Versi lingkungan dicatat supaya orang lain dapat memahami kondisi pengujian.

Saya memakai Python tiga titik dua belas, Flask tiga titik satu, dan MySQL delapan titik empat. Driver mysql connector juga dicatat versinya pada bukti. Pengujian pada kombinasi ini tidak otomatis membuktikan kompatibilitas dengan semua versi lama atau semua sistem operasi.

Bagian yang diuji secara langsung adalah pertukaran karakter non ASCII. Nama pelanggan berisi kata Café dengan aksen dan tanda centang dikirim sebagai JSON. Setelah disimpan, nilainya dibaca kembali melalui API. Hasil perbandingan menunjukkan nama yang diterima sama dengan nama yang dikirim. Nilai heksadesimal dari MySQL ikut dicatat sebagai bukti penyimpanan.

Tabel dan koneksi menggunakan utf delapan mb empat. Pada respons mentah, Flask dapat menuliskan karakter tertentu dalam bentuk escape Unicode. Itu tetap JSON yang sah. Karena itu pemeriksaan utama bukan apakah karakter terlihat secara literal di teks mentah, melainkan apakah hasil parsing mengembalikan nilai yang sama.

Kesimpulannya, jalur pertukaran data yang diuji berhasil mempertahankan karakter tersebut. Pengujian ini cukup untuk membuktikan contoh lintas client dan database, tetapi belum mencakup seluruh persoalan lokalisasi, zona waktu, atau format mata uang pada aplikasi produksi.

## 11:40 — 13:20 | Kontrak API dan klien

Selain charset, interoperabilitas memerlukan kontrak API yang jelas. Saya menambahkan dokumen OpenAPI versi tiga titik nol titik tiga. Di dalamnya ada path, metode HTTP, parameter, kebutuhan request, dan kode respons. Daftar operasi dari dokumen dibandingkan dengan rute aplikasi setelah parameter path dinormalisasi.

Hasilnya ada tujuh belas operasi pada kedua sisi. Kecocokan jumlah dan pasangan metode serta path merupakan pemeriksaan dasar. Ini belum berarti seluruh bentuk respons otomatis tervalidasi terhadap skema lengkap. Karena itu dokumentasi tetap perlu dibaca bersama koleksi Postman dan bukti pengujian.

Koleksi Postman berisi tujuh belas request. Koleksi ini disediakan agar demonstrasi dapat diulang oleh pemeriksa. Pengujian otomatis pada pekerjaan ini dijalankan memakai Python requests dan curl; keberadaan koleksi tidak saya samakan dengan klaim bahwa seluruh request sudah diklik manual melalui antarmuka Postman.

Ada pula konversi tipe data sebelum respons dikirim. Nilai Decimal dari MySQL dikonversi agar bisa diserialisasi, sedangkan tanggal ditulis sebagai string. Untuk versi pembelajaran ini nilai uang tampil sebagai angka JSON. Jika sistem dipakai untuk transaksi keuangan yang lebih kompleks, penggunaan Decimal sepanjang perhitungan atau satuan rupiah bulat perlu dipertimbangkan agar pembulatan lebih terkontrol.

Dengan kontrak yang terdokumentasi, client tidak perlu menebak apakah kegagalan ditandai kode HTTP atau sekadar teks. Konsistensi tersebut membuat integrasi lebih mudah diuji, diperbaiki, dan dipindahkan ke client lain.

## 13:20 — 15:00 | Cara mengukur performa

Untuk evaluasi performa, tujuh produk pada data awal terlalu sedikit untuk menunjukkan perbedaan rencana eksekusi secara berarti. Saya menyiapkan database benchmark terpisah yang berisi lima puluh ribu produk, delapan puluh ribu pesanan, serta seratus enam puluh ribu detail. Data ini bersifat sintetis dan dibuat agar eksperimen mudah diulang.

Empat pola query diperiksa. Pertama, pencarian nama produk dengan kata Kopi. Kedua, filter kategori yang diurutkan berdasarkan harga. Ketiga, filter status pesanan dan periode tanggal. Keempat, rekap jumlah terjual per produk. Masing-masing mewakili kebutuhan yang mungkin muncul pada katalog atau laporan toko.

EXPLAIN digunakan untuk melihat akses tabel, indeks yang dipilih, perkiraan baris, dan operasi pengurutan. EXPLAIN ANALYZE benar-benar menjalankan query dan menampilkan waktu serta jumlah baris aktual. Keduanya perlu dibaca bersama. Perkiraan optimizer tidak boleh diperlakukan sebagai waktu pengukuran nyata.

Saya juga mencatat lima belas request API berurutan untuk pencarian produk. Angka median digunakan sebagai ringkasan, tetapi ini bukan pengujian banyak pengguna bersamaan. Tidak ada klaim bahwa aplikasi sudah terbukti mampu menangani ribuan transaksi serentak.

Waktu dapat berubah karena cache, proses lain, serta kondisi mesin. Oleh sebab itu tabel sebelum dan sesudah disertai rencana query dan batasan metode. Perubahan struktur akses biasanya lebih menjelaskan alasan perbaikan daripada hanya menyebut satu angka waktu yang kebetulan kecil.

## 15:00 — 16:40 | Hasil: indeks perlu bukti

Hasil paling jelas terlihat pada query kategori dan harga. Sebelum perbaikan, MySQL membaca banyak produk dalam satu kategori lalu mengurutkannya. Setelah indeks gabungan kategori dan harga ditambahkan, urutan harga sudah tersedia di indeks. Query yang hanya membutuhkan dua puluh hasil dapat berhenti lebih awal.

Untuk pesanan, indeks status dan tanggal membantu pemilihan status sekaligus pembacaan rentang waktu. Pada rekap penjualan, indeks produk dan jumlah memungkinkan covering index. Nilai yang diperlukan tersedia di indeks sehingga pengambilan kolom dari tabel utama dapat dikurangi. Rekap tetap harus membaca banyak entri; covering index tidak membuat pekerjaan agregasi menjadi gratis.

Tabel pada layar menampilkan angka dari berkas hasil terakhir, dengan satuan milidetik. Angka tersebut merupakan satu pengamatan EXPLAIN ANALYZE, bukan rata-rata pengujian berulang yang besar. Perbandingan ini menunjukkan arah perbaikan pada kondisi lokal, bukan janji waktu yang sama pada komputer lain.

Percobaan FULLTEXT memberi pelajaran berbeda. Kata Kopi muncul pada banyak produk, sehingga indeks teks tidak memberikan keuntungan yang konsisten dibanding pencarian biasa. Selain itu, pencarian kata dan pencarian potongan teks tidak memiliki makna yang identik. Saya mempertahankan LIKE pada API agar perilaku pencarian tetap konsisten.

Penambahan indeks juga memiliki biaya: ruang penyimpanan dan pekerjaan tambahan ketika data ditulis. Karena itu keputusan akhir didasarkan pada pola query yang membutuhkan bantuan, bukan menambahkan sebanyak mungkin indeks tanpa melihat bukti.

## 16:40 — 18:20 | Refleksi mandiri dan amanah

Mengerjakan proyek ini secara mandiri membuat hubungan antara rancangan dan implementasi lebih terlihat. Saat mendesain tabel, foreign key tampak seperti aturan sederhana. Ketika endpoint penghapusan diuji, aturan itu berubah menjadi keputusan aplikasi: apakah data boleh dihapus, bagaimana responsnya, dan apa yang perlu dijelaskan kepada client.

Bagian transaksi juga memberikan pelajaran penting. Memeriksa stok saja tidak cukup. Pemeriksaan dan perubahan harus berada dalam batas transaksi yang benar. Penguncian baris membantu mengatur akses bersamaan, sedangkan rollback memastikan kegagalan tidak meninggalkan perubahan setengah jadi. Urutan penguncian yang konsisten mengurangi risiko deadlock, tetapi bukan jaminan semua deadlock mustahil terjadi.

Nilai amanah dalam tugas ini saya kaitkan dengan ketepatan bukti. Data sintetis harus disebut sintetis. Log hasil uji harus dapat dilacak. Percobaan yang tidak mempercepat query tetap dilaporkan. Saya juga membedakan tampilan ulang bukti demo dari rekaman interaksi langsung agar cara penyajiannya tidak menyesatkan.

Karena tidak bekerja dalam kelompok, kontribusi tidak dibagi secara fiktif ke beberapa anggota. Dokumentasi mencatat bagian pekerjaan yang diselesaikan secara mandiri. Penyesuaian aspek kerja sama dalam rubrik tetap perlu dikonfirmasi kepada dosen.

Naskah refleksi disediakan sebagai draf satu halaman untuk ditinjau kembali. Pemilik tugas perlu memastikan pengalaman dan pernyataan di dalamnya sesuai dengan pemahaman sendiri. Tujuannya agar laporan tidak hanya rapi, tetapi juga benar-benar dapat dijelaskan ketika menerima pertanyaan.

## 18:20 — 20:00 | Kesimpulan dan langkah lanjut

Sebagai penutup, proyek toko online UMKM ini sudah menghubungkan aplikasi Flask dengan lima tabel MySQL. Operasi CRUD berjalan pada pengujian lokal, dan checkout berhasil mempertahankan konsistensi stok serta pesanan ketika terjadi kegagalan di tengah transaksi.

Evaluasi keamanan menghasilkan perbaikan pada validasi panjang isian, batas jumlah item, dan pesan kesalahan. Uji hak akses menunjukkan akun aplikasi tidak dapat membuat atau menghapus tabel. Interoperabilitas dibuktikan melalui pertukaran JSON, karakter non ASCII, pencatatan versi, serta kecocokan operasi pada dokumentasi API.

Evaluasi performa menunjukkan indeks gabungan dan covering index dapat memperbaiki pola query tertentu. Namun FULLTEXT tidak dipaksakan menjadi solusi ketika hasilnya belum meyakinkan dan semantik pencariannya berbeda. Ini menjadi alasan mengapa pengukuran perlu dilakukan sebelum menyimpulkan bahwa sebuah teknik pasti lebih cepat.

Rekomendasi berikutnya adalah menambahkan autentikasi dan otorisasi, menguji checkout secara bersamaan, menyiapkan penanganan retry untuk konflik transaksi, dan mengukur beban yang lebih mendekati penggunaan nyata. Konfigurasi deployment juga perlu dipisahkan dari server pengembangan.

Berkas pengumpulan mencakup kode, SQL, README, dokumen rancangan, laporan evaluasi, tabel pengukuran, slide, bukti demo, serta draf refleksi individu. Tautan repositori GitHub tersedia di slide penutup dan dalam panduan proyek. Terima kasih atas perhatian Bapak atau Ibu. Wassalamualaikum warahmatullahi wabarakatuh.

Repositori: https://github.com/pradyanata/Tugas-Basis-Data
