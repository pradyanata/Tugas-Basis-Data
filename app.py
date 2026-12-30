"""API Toko Online UMKM - integrasi Flask + MySQL (Pertemuan 13).

Kasus 3: pelanggan, kategori, produk, pesanan, detail_pesanan.
Semua query memakai parameter %s; operasi checkout dibungkus transaksi
dengan SELECT ... FOR UPDATE agar stok tidak bisa dipakai dua kali bersamaan.
"""

import os
from datetime import datetime
from uuid import uuid4

from flask import Flask, jsonify, request
from mysql.connector import Error as MySQLError

from db import pool, rows_to_json

app = Flask(__name__)


class ApiError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.message = message
        self.status = status


@app.errorhandler(ApiError)
def handle_api_error(err):
    return jsonify(error=err.message), err.status


PESAN_DB_AMAN = {
    1062: "Data yang sama sudah terdaftar",
    1451: "Data ini masih dipakai oleh transaksi lain, tidak bisa dihapus",
    1452: "Data rujukan tidak ditemukan",
    1644: "Operasi database ditolak",
}

CONTOH_PESAN_DB = {
    1406: "Isian terlalu panjang untuk kolom yang disediakan",
}


@app.errorhandler(MySQLError)
def handle_mysql_error(err):
    """Kesalahan DB diterjemahkan ke pesan umum: tidak membocorkan nama kolom/tabel."""
    if err.errno == 1406:
        return jsonify(error=CONTOH_PESAN_DB[1406]), 400
    if err.errno in PESAN_DB_AMAN:
        return jsonify(error=PESAN_DB_AMAN[err.errno]), 409
    return jsonify(error="Operasi database ditolak. Periksa kembali isian Anda"), 400


@app.after_request
def tambah_header_keamanan(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Cache-Control"] = "no-store"
    return resp


def body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ApiError("Body harus berupa objek JSON", 400)
    return data


def required_str(data, key, max_len=255):
    val = data.get(key)
    if not isinstance(val, str) or not val.strip():
        raise ApiError(f"Kolom '{key}' wajib berupa teks tidak kosong", 400)
    val = val.strip()
    if len(val) > max_len:
        raise ApiError(f"Kolom '{key}' terlalu panjang (maks. {max_len} karakter)", 400)
    return val


def required_int(data, key, minimum=1):
    val = data.get(key)
    if isinstance(val, bool) or not isinstance(val, int) or val < minimum:
        raise ApiError(f"Kolom '{key}' wajib berupa bilangan bulat >= {minimum}", 400)
    return val


def required_money(data, key):
    val = data.get(key)
    if isinstance(val, bool) or not isinstance(val, (int, float)) or val <= 0:
        raise ApiError(f"Kolom '{key}' wajib berupa angka lebih dari 0", 400)
    return round(float(val), 2)


def connection():
    """Ambil koneksi dari pool; pemanggil wajib menutupnya di blok finally."""
    return pool.get_connection()


@app.get("/api/health")
def health():
    cn = connection()
    try:
        cur = cn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        return jsonify(status="ok", database=os.getenv("DB_NAME", "db_umkm_kasus3"))
    finally:
        cn.close()


# ------------------------------------------------------------------ kategori
@app.get("/api/kategori")
def list_kategori():
    cn = connection()
    try:
        cur = cn.cursor(dictionary=True)
        cur.execute("SELECT id_kategori, nama_kategori FROM kategori ORDER BY id_kategori")
        return jsonify(rows_to_json(cur.fetchall()))
    finally:
        cn.close()


@app.post("/api/kategori")
def tambah_kategori():
    nama = required_str(body(), "nama_kategori", 50)
    cn = connection()
    try:
        cur = cn.cursor()
        cur.execute("INSERT INTO kategori (nama_kategori) VALUES (%s)", (nama,))
        cn.commit()
        return jsonify(id_kategori=cur.lastrowid, nama_kategori=nama), 201
    except MySQLError as exc:
        cn.rollback()
        if exc.errno == 1062:
            raise ApiError("Nama kategori sudah terdaftar", 409)
        raise
    finally:
        cn.close()


# ----------------------------------------------------------------- pelanggan
PELANGGAN_COLS = ("nama", "email", "no_hp", "alamat")


def validate_pelanggan(data, partial=False):
    out = {}
    for key in PELANGGAN_COLS:
        if key in data or not partial:
            out[key] = required_str(data, key, {"nama": 100, "email": 120, "no_hp": 20, "alamat": 200}[key])
    return out


@app.get("/api/pelanggan")
def list_pelanggan():
    cn = connection()
    try:
        cur = cn.cursor(dictionary=True)
        cur.execute(
            "SELECT id_pelanggan, nama, email, no_hp, alamat, dibuat_pada "
            "FROM pelanggan ORDER BY id_pelanggan"
        )
        return jsonify(rows_to_json(cur.fetchall()))
    finally:
        cn.close()


@app.get("/api/pelanggan/<int:pid>")
def detail_pelanggan(pid):
    cn = connection()
    try:
        cur = cn.cursor(dictionary=True)
        cur.execute(
            "SELECT id_pelanggan, nama, email, no_hp, alamat, dibuat_pada "
            "FROM pelanggan WHERE id_pelanggan = %s",
            (pid,),
        )
        row = cur.fetchone()
        if row is None:
            raise ApiError(f"Pelanggan id {pid} tidak ditemukan", 404)
        return jsonify(rows_to_json([row])[0])
    finally:
        cn.close()


@app.post("/api/pelanggan")
def tambah_pelanggan():
    v = validate_pelanggan(body())
    cn = connection()
    try:
        cur = cn.cursor()
        cur.execute(
            "INSERT INTO pelanggan (nama, email, no_hp, alamat) "
            "VALUES (%s, %s, %s, %s)",
            (v["nama"], v["email"], v["no_hp"], v["alamat"]),
        )
        cn.commit()
        return jsonify(id_pelanggan=cur.lastrowid, **v), 201
    except MySQLError as exc:
        cn.rollback()
        if exc.errno == 1062:
            raise ApiError("Email pelanggan sudah terdaftar", 409)
        raise
    finally:
        cn.close()


@app.put("/api/pelanggan/<int:pid>")
def ubah_pelanggan(pid):
    v = validate_pelanggan(body())
    cn = connection()
    try:
        cur = cn.cursor()
        cur.execute(
            "UPDATE pelanggan SET nama=%s, email=%s, no_hp=%s, alamat=%s "
            "WHERE id_pelanggan=%s",
            (v["nama"], v["email"], v["no_hp"], v["alamat"], pid),
        )
        if cur.rowcount == 0:
            cn.rollback()
            raise ApiError(f"Pelanggan id {pid} tidak ditemukan", 404)
        cn.commit()
        return jsonify(id_pelanggan=pid, **v)
    except MySQLError as exc:
        cn.rollback()
        if exc.errno == 1062:
            raise ApiError("Email pelanggan sudah terdaftar", 409)
        raise
    finally:
        cn.close()


@app.delete("/api/pelanggan/<int:pid>")
def hapus_pelanggan(pid):
    cn = connection()
    try:
        cur = cn.cursor()
        cur.execute("DELETE FROM pelanggan WHERE id_pelanggan=%s", (pid,))
        if cur.rowcount == 0:
            cn.rollback()
            raise ApiError(f"Pelanggan id {pid} tidak ditemukan", 404)
        cn.commit()
        return "", 204
    except MySQLError as exc:
        cn.rollback()
        if exc.errno == 1451:
            raise ApiError("Pelanggan sudah punya pesanan, tidak bisa dihapus", 409)
        raise
    finally:
        cn.close()


# -------------------------------------------------------------------- produk
@app.get("/api/produk")
def list_produk():
    where, args = [], []
    kategori = request.args.get("kategori", type=int)
    q = request.args.get("q", "").strip()
    if kategori is not None:
        where.append("p.id_kategori = %s")
        args.append(kategori)
    if q:
        # Pertahankan pencarian substring; FULLTEXT diuji terpisah karena
        # semantik kata dan substring tidak sama.
        where.append("p.nama_produk LIKE %s")
        args.append(f"%{q}%")
    sql = (
        "SELECT p.id_produk, p.kode_produk, p.nama_produk, p.id_kategori, "
        "k.nama_kategori, p.harga, p.stok, p.aktif "
        "FROM produk p JOIN kategori k ON k.id_kategori = p.id_kategori"
    )
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY p.id_produk LIMIT 100"
    cn = connection()
    try:
        cur = cn.cursor(dictionary=True)
        cur.execute(sql, tuple(args))
        return jsonify(rows_to_json(cur.fetchall()))
    finally:
        cn.close()


@app.get("/api/produk/<int:prodid>")
def detail_produk(prodid):
    cn = connection()
    try:
        cur = cn.cursor(dictionary=True)
        cur.execute(
            "SELECT p.id_produk, p.kode_produk, p.nama_produk, p.id_kategori, "
            "k.nama_kategori, p.harga, p.stok, p.aktif "
            "FROM produk p JOIN kategori k ON k.id_kategori = p.id_kategori "
            "WHERE p.id_produk = %s",
            (prodid,),
        )
        row = cur.fetchone()
        if row is None:
            raise ApiError(f"Produk id {prodid} tidak ditemukan", 404)
        return jsonify(rows_to_json([row])[0])
    finally:
        cn.close()


@app.post("/api/produk")
def tambah_produk():
    d = body()
    v = {
        "kode_produk": required_str(d, "kode_produk", 20),
        "nama_produk": required_str(d, "nama_produk", 100),
        "id_kategori": required_int(d, "id_kategori"),
        "harga": required_money(d, "harga"),
        "stok": required_int(d, "stok", 0),
    }
    cn = connection()
    try:
        cur = cn.cursor()
        cur.execute(
            "INSERT INTO produk (kode_produk, nama_produk, id_kategori, harga, stok) "
            "VALUES (%s, %s, %s, %s, %s)",
            (v["kode_produk"], v["nama_produk"], v["id_kategori"], v["harga"], v["stok"]),
        )
        cn.commit()
        return jsonify(id_produk=cur.lastrowid, **v), 201
    except MySQLError as exc:
        cn.rollback()
        if exc.errno == 1062:
            raise ApiError("Kode produk sudah terdaftar", 409)
        if exc.errno == 1452:
            raise ApiError("Kategori tidak ditemukan", 404)
        raise
    finally:
        cn.close()


@app.put("/api/produk/<int:prodid>")
def ubah_produk(prodid):
    d = body()
    v = {
        "nama_produk": required_str(d, "nama_produk", 100),
        "id_kategori": required_int(d, "id_kategori"),
        "harga": required_money(d, "harga"),
        "stok": required_int(d, "stok", 0),
    }
    cn = connection()
    try:
        cur = cn.cursor()
        cur.execute(
            "UPDATE produk SET nama_produk=%s, id_kategori=%s, harga=%s, stok=%s "
            "WHERE id_produk=%s",
            (v["nama_produk"], v["id_kategori"], v["harga"], v["stok"], prodid),
        )
        if cur.rowcount == 0:
            cn.rollback()
            raise ApiError(f"Produk id {prodid} tidak ditemukan", 404)
        cn.commit()
        return jsonify(id_produk=prodid, **v)
    except MySQLError as exc:
        cn.rollback()
        if exc.errno == 1452:
            raise ApiError("Kategori tidak ditemukan", 404)
        raise
    finally:
        cn.close()


@app.delete("/api/produk/<int:prodid>")
def hapus_produk(prodid):
    cn = connection()
    try:
        cur = cn.cursor()
        cur.execute("DELETE FROM produk WHERE id_produk=%s", (prodid,))
        if cur.rowcount == 0:
            cn.rollback()
            raise ApiError(f"Produk id {prodid} tidak ditemukan", 404)
        cn.commit()
        return "", 204
    except MySQLError as exc:
        cn.rollback()
        if exc.errno == 1451:
            raise ApiError("Produk sudah terikat pada detail pesanan, tidak bisa dihapus", 409)
        raise
    finally:
        cn.close()


# ------------------------------------------------------------------- pesanan
def fetch_pesanan(cur, pid):
    cur.execute(
        "SELECT o.id_pesanan, o.nomor_pesanan, o.id_pelanggan, c.nama AS nama_pelanggan, "
        "o.tanggal_pesanan, o.status, o.total_harga, o.catatan "
        "FROM pesanan o JOIN pelanggan c ON c.id_pelanggan = o.id_pelanggan "
        "WHERE o.id_pesanan = %s",
        (pid,),
    )
    header = cur.fetchone()
    if header is None:
        return None
    cur.execute(
        "SELECT d.id_detail, d.id_produk, p.nama_produk, d.jumlah, "
        "d.harga_satuan, d.subtotal "
        "FROM detail_pesanan d JOIN produk p ON p.id_produk = d.id_produk "
        "WHERE d.id_pesanan = %s ORDER BY d.id_detail",
        (pid,),
    )
    header["items"] = rows_to_json(cur.fetchall())
    return rows_to_json([header])[0]


@app.get("/api/pesanan")
def list_pesanan():
    cn = connection()
    try:
        cur = cn.cursor(dictionary=True)
        cur.execute(
            "SELECT o.id_pesanan, o.nomor_pesanan, o.id_pelanggan, c.nama AS nama_pelanggan, "
            "o.tanggal_pesanan, o.status, o.total_harga "
            "FROM pesanan o JOIN pelanggan c ON c.id_pelanggan = o.id_pelanggan "
            "ORDER BY o.id_pesanan DESC LIMIT 100"
        )
        return jsonify(rows_to_json(cur.fetchall()))
    finally:
        cn.close()


@app.get("/api/pesanan/<int:pid>")
def detail_pesanan_api(pid):
    cn = connection()
    try:
        cur = cn.cursor(dictionary=True)
        data = fetch_pesanan(cur, pid)
        if data is None:
            raise ApiError(f"Pesanan id {pid} tidak ditemukan", 404)
        return jsonify(data)
    finally:
        cn.close()


@app.patch("/api/pesanan/<int:pid>/status")
def ubah_status_pesanan(pid):
    status = required_str(body(), "status", 20)
    allowed = {"Diproses", "Dikirim", "Selesai", "Dibatalkan"}
    if status not in allowed:
        raise ApiError(f"Status harus salah satu dari: {', '.join(sorted(allowed))}", 400)
    cn = connection()
    try:
        cur = cn.cursor()
        cur.execute("UPDATE pesanan SET status = %s WHERE id_pesanan = %s", (status, pid))
        if cur.rowcount == 0:
            cn.rollback()
            raise ApiError(f"Pesanan id {pid} tidak ditemukan", 404)
        cn.commit()
        return jsonify(id_pesanan=pid, status=status)
    finally:
        cn.close()


# ------------------------------------------- transaksi checkout (atomicitas)
def parse_items(raw_items):
    if not isinstance(raw_items, list) or not raw_items:
        raise ApiError("'items' wajib berupa daftar Items tidak kosong", 400)
    if len(raw_items) > 20:
        raise ApiError("Satu checkout maksimal 20 item", 400)
    gabungan = {}
    for idx, item in enumerate(raw_items):
        if not isinstance(item, dict):
            raise ApiError(f"Item ke-{idx + 1} harus berupa objek JSON", 400)
        pid = required_int(item, "id_produk")
        jml = required_int(item, "jumlah")
        gabungan[pid] = gabungan.get(pid, 0) + jml
    return sorted(gabungan.items())


@app.post("/api/checkout")
def checkout():
    """Satu operasi bisnis lintas tabel: cek & kunci stok, potong stok,
    buat header pesanan, buat detail pesanan. Semua commit atau semua rollback.
    """
    d = body()
    id_pelanggan = required_int(d, "id_pelanggan")
    items = parse_items(d.get("items"))
    catatan = d.get("catatan")
    if catatan is not None:
        if not isinstance(catatan, str):
            raise ApiError("'catatan' harus berupa teks", 400)
        if len(catatan) > 255:
            raise ApiError("'catatan' maksimal 255 karakter", 400)
    if len(items) > 20:
        raise ApiError("Satu checkout maksimal 20 item berbeda", 400)
    for _, jumlah in items:
        if jumlah > 1000:
            raise ApiError("Jumlah per item maksimal 1000", 400)

    cn = connection()
    try:
        cn.start_transaction()
        cur = cn.cursor(dictionary=True)

        cur.execute("SELECT id_pelanggan FROM pelanggan WHERE id_pelanggan = %s", (id_pelanggan,))
        if cur.fetchone() is None:
            raise ApiError(f"Pelanggan id {id_pelanggan} tidak ditemukan", 404)

        # Kunci baris produk sesuai urutan id untuk menghindari deadlock
        locked = []
        for prodid, jumlah in items:
            cur.execute(
                "SELECT id_produk, nama_produk, harga, stok, aktif "
                "FROM produk WHERE id_produk = %s FOR UPDATE",
                (prodid,),
            )
            p = cur.fetchone()
            if p is None:
                raise ApiError(f"Produk id {prodid} tidak ditemukan", 404)
            if not p["aktif"]:
                raise ApiError(f"Produk '{p['nama_produk']}' tidak aktif", 400)
            if p["stok"] < jumlah:
                raise ApiError(
                    f"Stok '{p['nama_produk']}' tidak cukup: tersedia {p['stok']}, diminta {jumlah}",
                    409,
                )
            locked.append((p, jumlah))

        total = round(sum(float(p["harga"]) * jml for p, jml in locked), 2)
        nomor = "ORD-" + datetime.now().strftime("%Y%m%d") + "-" + uuid4().hex[:8].upper()

        cur.execute(
            "INSERT INTO pesanan (nomor_pesanan, id_pelanggan, status, total_harga, catatan) "
            "VALUES (%s, %s, 'Diproses', %s, %s)",
            (nomor, id_pelanggan, total, catatan),
        )
        id_pesanan = cur.lastrowid

        for p, jumlah in locked:
            cur.execute(
                "UPDATE produk SET stok = stok - %s WHERE id_produk = %s AND stok >= %s",
                (jumlah, p["id_produk"], jumlah),
            )
            if cur.rowcount != 1:
                raise ApiError(f"Stok '{p['nama_produk']}' berubah saat transaksi, dibatalkan", 409)
            subtotal = round(float(p["harga"]) * jumlah, 2)
            cur.execute(
                "INSERT INTO detail_pesanan "
                "(id_pesanan, id_produk, jumlah, harga_satuan, subtotal) "
                "VALUES (%s, %s, %s, %s, %s)",
                (id_pesanan, p["id_produk"], jumlah, float(p["harga"]), subtotal),
            )

        cn.commit()
        return jsonify(fetch_pesanan(cur, id_pesanan)), 201
    except (ApiError, MySQLError):
        cn.rollback()
        raise
    except Exception:
        cn.rollback()
        raise
    finally:
        cn.close()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
