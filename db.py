"""Konfigurasi koneksi dan connection pool MySQL.

Kredensial dibaca dari file .env sehingga tidak ada kata sandi yang tertulis
di dalam kode sumber. Pool dipakai ulang agar setiap permintaan API tidak
membuka koneksi TCP baru ke MySQL.
"""

import os
from decimal import Decimal
from datetime import date, datetime

import mysql.connector
from mysql.connector import pooling
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

pool = pooling.MySQLConnectionPool(
    pool_name="umkm_app",
    pool_size=int(os.getenv("DB_POOL_SIZE", "5")),
    host=os.getenv("DB_HOST", "127.0.0.1"),
    port=int(os.getenv("DB_PORT", "3306")),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME"),
    charset="utf8mb4",
    autocommit=False,
)


def json_safe(value):
    """Ubah Decimal/date/datetime dari MySQL ke tipe yang bisa di-jsonify."""
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (date, datetime)):
        return value.isoformat(sep=" ") if isinstance(value, datetime) else value.isoformat()
    if isinstance(value, bytes):
        return value.decode("utf-8")
    if isinstance(value, dict):
        return {k: json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(v) for v in value]
    return value


def rows_to_json(rows):
    return [json_safe(r) for r in rows]
