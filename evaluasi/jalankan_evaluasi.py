"""Runner evaluasi PjBL: keamanan, interoperabilitas, performa (sebelum / sesudah).

Pemakaian:
  python evaluasi/jalankan_evaluasi.py before
  python evaluasi/jalankan_evaluasi.py after
Server Flask harus sudah berjalan dan .env diarahkan ke database yang diuji.
"""

import io
import json
import os
import re
import statistics
import subprocess
import sys
import time
from datetime import datetime

import requests
from dotenv import load_dotenv

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HASIL = os.path.join(ROOT, "evaluasi", "hasil")
os.makedirs(HASIL, exist_ok=True)
MYSQL = r"C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe"
load_dotenv(os.path.join(ROOT, ".env"))
BASE = os.getenv("API_BASE", "http://127.0.0.1:5000")

log = []


def say(s=""):
    log.append(str(s))
    print(s)


def write(name):
    path = os.path.join(HASIL, name)
    with io.open(path, "w", encoding="utf-8", newline="\r\n") as f:
        f.write("\n".join(log) + "\n")
    print("WRITTEN:", path)
    log.clear()


def sql(query, db="db_umkm_bench", user="root", password=None, tabular=False):
    # Susun argumen tanpa menyisipkan opsi di antara -u dan nama pengguna.
    cmd = [MYSQL, "--default-character-set=utf8mb4", "-u", user, "-h", "127.0.0.1", "-P", "3307"]
    if password:
        cmd += ["--password=" + password]
    if tabular:
        cmd.append("--table")
    if db:
        cmd += ["-D", db, "-e", query]
    else:
        cmd += ["-e", query]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout.strip() + ("\n" + p.stderr.strip() if p.stderr.strip() else "")).strip()


def http(method, path, payload=None, headers=None, label=""):
    r = requests.request(method, BASE + path, json=payload, headers=headers, timeout=30)
    try:
        body = json.dumps(r.json(), ensure_ascii=False)
    except ValueError:
        body = r.text[:300]
    say(f"[{method} {path}] {label}")
    say("  Status : " + str(r.status_code))
    say("  CT     : " + r.headers.get("Content-Type", "-") +
        " | X-Content-Type-Options: " + r.headers.get("X-Content-Type-Options", "-") +
        " | Cache-Control: " + r.headers.get("Cache-Control", "-"))
    say("  Respons: " + body[:420])
    say()
    return r


def keamanan(phase):
    say("EVALUASI KEAMANAN - FASE " + phase.upper())
    say("Waktu: " + datetime.now().isoformat(timespec="seconds"))
    say("=" * 90)
    say()
    say("K1. SQL Injection pada parameter pencarian")
    n0 = sql("SELECT COUNT(*) FROM produk;")[1]
    for payload in ["' OR '1'='1", "'; DROP TABLE produk; --", "1' UNION SELECT 1,2,3,4,5 -- "]:
        r = requests.get(BASE + "/api/produk", params={"q": payload}, timeout=30)
        say(f"  payload={payload!r} -> {r.status_code}, {r.text[:160]}")
    n1 = sql("SELECT COUNT(*) FROM produk;")[1]
    say(f"  Jumlah baris produk sebelum={n0}, sesudah={n1} (tabel utuh)")
    say()

    say("K2. Kebocoran detail skema pada pesan error")
    panjang = "x" * 300
    r = http("POST", "/api/checkout", {
        "id_pelanggan": 1,
        "items": [{"id_produk": 1, "jumlah": 1}],
        "catatan": panjang,
    }, label="catatan 300 karakter (melebihi VARCHAR(255))")
    bocor = any(k in r.text.lower() for k in ["column", "row 1", "varchar", "db_umkm"])
    say("  Mengandung nama kolom/tabel/struktur internal? " + ("YA (temuan)" if bocor else "TIDAK (aman)"))
    say()

    say("K3. Batas jumlah item transaksi")
    banyak = [{"id_produk": 1, "jumlah": 1}] * 60
    r = http("POST", "/api/checkout", {"id_pelanggan": 1, "items": banyak},
             label="60 item dalam satu checkout")
    say()

    say("K4. Hak akses user aplikasi (least privilege)")
    rc, out = sql("DROP TABLE produk;", user="app_umkm", password=os.environ["DB_PASSWORD"])
    say("  app_umkm menjalankan DROP TABLE produk -> " + out.replace("\n", " | "))
    rc, out = sql("CREATE TABLE uji_ddl (id INT);", user="app_umkm", password=os.environ["DB_PASSWORD"])
    say("  app_umkm menjalankan CREATE TABLE -> " + out.replace("\n", " | "))
    rc, out = sql("SHOW GRANTS FOR 'app_umkm'@'127.0.0.1';")
    say("  " + out.replace("\n", "\n  "))
    say()

    say("K5. Kredensial tidak tertulis di kode sumber yang ter-commit")
    p = subprocess.run(["git", "grep", "-l", "-F", os.environ["DB_PASSWORD"]], cwd=ROOT,
                       capture_output=True, text=True)
    if p.returncode not in (0, 1):
        raise RuntimeError(p.stderr)
    say("  Pencarian kredensial aktif pada file terlacak -> " + ("TIDAK ADA" if p.returncode == 1 else p.stdout.strip()))
    p = subprocess.run(["git", "check-ignore", "-v", ".env"], cwd=ROOT, capture_output=True, text=True)
    say("  git check-ignore -v .env -> " + (p.stdout.strip() or "(tidak terabaikan)"))
    say()
    write(f"Keamanan_{phase}.txt")


def interoperabilitas():
    say("EVALUASI INTEROPERABILITAS")
    say("Waktu: " + datetime.now().isoformat(timespec="seconds"))
    say("=" * 90)
    say()

    say("I1. Versi lingkungan")
    for cmd in [[sys.executable, "-c", "import sys, flask, mysql.connector, dotenv; print('Python', sys.version.split()[0], '| Flask', flask.__version__, '| mysql-connector-python', mysql.connector.__version__)"],
                [MYSQL, "-u", "root", "-h", "127.0.0.1", "-P", "3307", "-e", "SELECT VERSION() AS mysql_version, @@character_set_server AS charset_server, @@collation_server AS collation_server;"]]:
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        say("  " + p.stdout.strip().replace("\n", "\n  "))
    say()

    say("I2. Charset utf8mb4 pada skema dan koneksi")
    rc, out = sql("SELECT TABLE_NAME, TABLE_COLLATION FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE() ORDER BY TABLE_NAME;",
                  db="db_umkm_kasus3", tabular=True)
    say("  " + out.replace("\n", "\n  "))
    say()

    say("I3. UTF-8 bulat-bulat (karakter non-ASCII) lewat JSON -> MySQL -> JSON")
    nama = "Café Batik Gresik ✓"
    r = http("POST", "/api/pelanggan", {
        "nama": nama, "email": "utf8@contoh.id",
        "no_hp": "081288889999", "alamat": "Jl. Embun Pagi No. 8, Gresik"
    }, label="POST nama dengan aksen & tanda centang")
    pid = r.json().get("id_pelanggan") if r.status_code == 201 else None
    if pid:
        rc, out = sql(f"SELECT id_pelanggan, nama, HEX(nama) FROM pelanggan WHERE id_pelanggan = {pid};",
                      db="db_umkm_bench")
        say("  MySQL menyimpan: " + out.replace("\n", " | "))
        r2 = requests.get(f"{BASE}/api/pelanggan/{pid}", timeout=30)
        say(f"  GET kembali -> {r2.status_code}, nama == input? {r2.json().get('nama') == nama}")
        say("  Raw JSON mengandung karakter UTF-8 literal? " + str(nama.encode("utf-8") in r2.content))
        requests.delete(f"{BASE}/api/pelanggan/{pid}", timeout=30)
    say()

    say("I4. Kesesuaian dokumentasi OpenAPI dengan rute Flask")
    try:
        import yaml
        spec = yaml.safe_load(io.open(os.path.join(ROOT, "openapi.yaml"), encoding="utf-8"))
        http_methods = {"get", "post", "put", "patch", "delete"}
        doc_routes = {(p.lower(), m.lower()) for p, ops in spec["paths"].items()
                      for m in ops if m.lower() in http_methods}
        import importlib.util
        sys.path.insert(0, ROOT)
        sp = importlib.util.spec_from_file_location("app_eval", os.path.join(ROOT, "app.py"))
        mod = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(mod)
        norm = lambda r: re.sub(r"<(?:int:)?\w+>", "{id}", r)
        app_routes = {(norm(r.rule).lower(), m.lower()) for r in mod.app.url_map.iter_rules()
                      for m in r.methods if m.lower() in http_methods and not r.rule.startswith("/static")}
        say("  Jumlah operasi Flask  : " + str(len(app_routes)))
        say("  Jumlah operasi OpenAPI: " + str(len(doc_routes)))
        say("  Sama persis? " + str(app_routes == doc_routes))
        if app_routes != doc_routes:
            say("  Selisih Flask-OpenAPI: " + str(sorted(app_routes - doc_routes)))
            say("  Selisih OpenAPI-Flask: " + str(sorted(doc_routes - app_routes)))
        say("  OpenAPI version: " + spec.get("openapi", "-"))
    except Exception as exc:
        say("  ERROR membaca OpenAPI: " + repr(exc))
    say()

    say("I5. Klien berbeda (curl) & koleksi Postman")
    p = subprocess.run(["curl", "-s", "-i", BASE + "/api/health"], capture_output=True, text=True)
    say("  curl -i /api/health -> " + p.stdout.strip().replace("\n", " | ")[:300])
    coll = json.load(io.open(os.path.join(ROOT, "postman_collection.json"), encoding="utf-8"))
    say("  Postman collection valid JSON, jumlah request: " + str(len(coll["item"])))
    say()
    write("Interoperabilitas.txt")


def performa(phase):
    say("EVALUASI PERFORMA - FASE " + phase.upper() + " (db_umkm_bench: 50.000 produk, 80.000 pesanan, 160.000 detail)")
    say("Waktu: " + datetime.now().isoformat(timespec="seconds"))
    say("=" * 90)
    say()
    p = subprocess.run(
        [MYSQL, "-u", "root", "-h", "127.0.0.1", "-P", "3307", "--table"],
        stdin=io.open(os.path.join(ROOT, "evaluasi", "sql", "explain_queries.sql"), encoding="utf-8"),
        capture_output=True, text=True, encoding="utf-8", errors="replace"
    )
    say(p.stdout.strip())
    if p.stderr.strip():
        say("STDERR: " + p.stderr.strip())
    say()

    say("LATENSI API (GET /api/produk?q=Kopi, 15 permintaan berurutan)")
    times = []
    status = None
    for _ in range(15):
        t0 = time.perf_counter()
        r = requests.get(BASE + "/api/produk", params={"q": "Kopi"}, timeout=60)
        times.append((time.perf_counter() - t0) * 1000)
        status = r.status_code
        n_hasil = len(r.json()) if r.status_code == 200 else -1
    say(f"  Status={status}, baris hasil={n_hasil}")
    say(f"  min={min(times):.2f} ms | median={statistics.median(times):.2f} ms | "
        f"rata-rata={statistics.mean(times):.2f} ms | maks={max(times):.2f} ms")
    say("  semua waktu (ms): " + ", ".join(f"{t:.2f}" for t in times))
    say()
    write(f"Performa_EXPLAIN_{phase}.txt")


if __name__ == "__main__":
    phase = sys.argv[1] if len(sys.argv) > 1 else "before"
    if phase == "before":
        keamanan("sebelum")
        performa("sebelum")
    elif phase == "after":
        keamanan("sesudah")
        interoperabilitas()
        performa("sesudah")
    else:
        raise SystemExit("pilih: before | after")
