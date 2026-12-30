"""Uji endpoint dan transaksi API Toko UMKM terhadap server Flask yang berjalan.

Jalankan server dulu:  python app.py
Lalu:                  pytest -q tests/test_api.py
"""

import os
from uuid import uuid4

import pytest
import requests

BASE = os.getenv("API_BASE", "http://127.0.0.1:5000")


@pytest.fixture(scope="session")
def api():
    r = requests.get(f"{BASE}/api/health", timeout=10)
    assert r.status_code == 200, "Server API tidak berjalan di " + BASE
    return BASE


def stok_produk(api, pid):
    return requests.get(f"{api}/api/produk/{pid}", timeout=10).json()["stok"]


def jumlah_pesanan(api):
    return len(requests.get(f"{api}/api/pesanan", timeout=10).json())


def test_health(api):
    r = requests.get(f"{api}/api/health", timeout=10)
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_get_list_dan_detail(api):
    assert requests.get(f"{api}/api/kategori", timeout=10).status_code == 200
    pel = requests.get(f"{api}/api/pelanggan", timeout=10)
    assert pel.status_code == 200 and len(pel.json()) >= 4
    first = pel.json()[0]["id_pelanggan"]
    assert requests.get(f"{api}/api/pelanggan/{first}", timeout=10).status_code == 200
    assert requests.get(f"{api}/api/pelanggan/999999", timeout=10).status_code == 404
    prd = requests.get(f"{api}/api/produk", timeout=10)
    assert prd.status_code == 200 and len(prd.json()) >= 7
    assert requests.get(f"{api}/api/produk/{prd.json()[0]['id_produk']}", timeout=10).status_code == 200


def test_crud_pelanggan(api):
    tag = uuid4().hex[:8]
    payload = {
        "nama": "Pelanggan Uji " + tag,
        "email": f"uji{tag}@contoh.id",
        "no_hp": "081299990000",
        "alamat": "Jl. Uji No. 1, Gresik",
    }
    r = requests.post(f"{api}/api/pelanggan", json=payload, timeout=10)
    assert r.status_code == 201
    pid = r.json()["id_pelanggan"]
    assert requests.get(f"{api}/api/pelanggan/{pid}", timeout=10).json()["nama"] == payload["nama"]

    payload["nama"] = "Pelanggan Uji Ubah " + tag
    r = requests.put(f"{api}/api/pelanggan/{pid}", json=payload, timeout=10)
    assert r.status_code == 200
    assert requests.get(f"{api}/api/pelanggan/{pid}", timeout=10).json()["nama"] == payload["nama"]

    assert requests.delete(f"{api}/api/pelanggan/{pid}", timeout=10).status_code == 204
    assert requests.get(f"{api}/api/pelanggan/{pid}", timeout=10).status_code == 404

    # Validasi input dan duplikat email
    assert requests.post(f"{api}/api/pelanggan", json={"nama": ""}, timeout=10).status_code == 400
    assert requests.post(f"{api}/api/pelanggan", json=payload, timeout=10).status_code == 201
    assert requests.post(f"{api}/api/pelanggan", json=payload, timeout=10).status_code == 409


def test_crud_produk_dan_relasi(api):
    tag = uuid4().hex[:6]
    payload = {
        "kode_produk": "TST-" + tag,
        "nama_produk": "Produk Uji " + tag,
        "id_kategori": 1,
        "harga": 12500,
        "stok": 9,
    }
    r = requests.post(f"{api}/api/produk", json=payload, timeout=10)
    assert r.status_code == 201
    prodid = r.json()["id_produk"]
    assert requests.get(f"{api}/api/produk/{prodid}", timeout=10).json()["stok"] == 9

    payload["harga"] = 13000
    assert requests.put(f"{api}/api/produk/{prodid}", json=payload, timeout=10).status_code == 200
    assert requests.get(f"{api}/api/produk/{prodid}", timeout=10).json()["harga"] == 13000
    assert requests.delete(f"{api}/api/produk/{prodid}", timeout=10).status_code == 204

    # Foreign key: kategori tidak ada -> 404
    payload["id_kategori"] = 99999
    assert requests.post(f"{api}/api/produk", json=payload, timeout=10).status_code == 404
    # Kode duplikat -> 409
    payload["id_kategori"] = 1
    r = requests.post(f"{api}/api/produk", json=payload, timeout=10)
    assert r.status_code == 201
    assert requests.post(f"{api}/api/produk", json=payload, timeout=10).status_code == 409
    # Produk yang sudah dipakai pesanan tidak bisa dihapus (FK RESTRICT)
    assert requests.delete(f"{api}/api/produk/1", timeout=10).status_code == 409


def test_checkout_berhasil(api):
    stok1, stok7 = stok_produk(api, 1), stok_produk(api, 7)
    n_sebelum = jumlah_pesanan(api)
    r = requests.post(
        f"{api}/api/checkout",
        json={"id_pelanggan": 2, "items": [{"id_produk": 1, "jumlah": 2}, {"id_produk": 7, "jumlah": 1}]},
        timeout=10,
    )
    assert r.status_code == 201, r.text
    data = r.json()
    assert data["total_harga"] == 59000.0
    assert len(data["items"]) == 2
    assert stok_produk(api, 1) == stok1 - 2
    assert stok_produk(api, 7) == stok7 - 1
    assert jumlah_pesanan(api) == n_sebelum + 1
    assert requests.get(f"{api}/api/pesanan/{data['id_pesanan']}", timeout=10).json()["total_harga"] == 59000.0


def test_checkout_gagal_rollback(api):
    """Satu item valid + satu item stok kurang: tidak boleh ada perubahan apa pun."""
    stok1, stok7 = stok_produk(api, 1), stok_produk(api, 7)
    n_sebelum = jumlah_pesanan(api)
    r = requests.post(
        f"{api}/api/checkout",
        json={"id_pelanggan": 2, "items": [{"id_produk": 1, "jumlah": 2}, {"id_produk": 7, "jumlah": 999}]},
        timeout=10,
    )
    assert r.status_code == 409, r.text
    assert "tidak cukup" in r.json()["error"]
    assert stok_produk(api, 1) == stok1
    assert stok_produk(api, 7) == stok7
    assert jumlah_pesanan(api) == n_sebelum

    # Pelanggan tidak ada dan produk tidak ada juga tidak boleh menyisakan perubahan
    r = requests.post(
        f"{api}/api/checkout",
        json={"id_pelanggan": 999999, "items": [{"id_produk": 1, "jumlah": 1}]},
        timeout=10,
    )
    assert r.status_code == 404
    assert stok_produk(api, 1) == stok1
    assert jumlah_pesanan(api) == n_sebelum


def test_status_pesanan_dan_query_berparameter(api):
    pid = requests.get(f"{api}/api/pesanan", timeout=10).json()[0]["id_pesanan"]
    assert requests.patch(f"{api}/api/pesanan/{pid}/status", json={"status": "Dikirim"}, timeout=10).status_code == 200
    assert requests.patch(f"{api}/api/pesanan/{pid}/status", json={"status": "Asal"}, timeout=10).status_code == 400
    # String yang menyerupai injeksi SQL tidak boleh merusak query atau membocorkan semua baris
    r = requests.get(f"{api}/api/produk", params={"q": "' OR '1'='1"}, timeout=10)
    assert r.status_code == 200
    assert r.json() == []
