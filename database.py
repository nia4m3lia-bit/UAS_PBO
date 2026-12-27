import sqlite3
from pathlib import Path
from models import buat_objek_produk
from exceptions import ProdukTidakDitemukanError


class Database:
    def __init__(self, db_path=None):
        folder = Path(__file__).resolve().parent / "database"
        folder.mkdir(exist_ok=True)
        self.db_path = str(db_path or (folder / "umkm_pos.db"))
        self.buat_tabel()

    def koneksi(self):
        return sqlite3.connect(self.db_path)

    def buat_tabel(self):
        with self.koneksi() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS produk (
                    id_produk INTEGER PRIMARY KEY AUTOINCREMENT,
                    jenis TEXT NOT NULL,
                    nama TEXT NOT NULL,
                    harga REAL NOT NULL,
                    stok INTEGER NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS transaksi (
                    id_transaksi INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_produk INTEGER NOT NULL,
                    nama_produk TEXT NOT NULL,
                    jenis TEXT NOT NULL,
                    jumlah INTEGER NOT NULL,
                    total REAL NOT NULL,
                    tanggal DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def tambah_produk(self, jenis, nama, harga, stok):
        with self.koneksi() as conn:
            cursor = conn.execute(
                "INSERT INTO produk (jenis, nama, harga, stok) VALUES (?, ?, ?, ?)",
                (jenis, nama, harga, stok)
            )
            return cursor.lastrowid

    def tampil_produk(self):
        with self.koneksi() as conn:
            rows = conn.execute(
                "SELECT id_produk, jenis, nama, harga, stok FROM produk ORDER BY id_produk DESC"
            ).fetchall()
        # Collections of Objects: hasil database disimpan sebagai list berisi objek.
        return [buat_objek_produk(row[0], row[1], row[2], row[3], row[4]) for row in rows]

    def ambil_produk(self, id_produk):
        with self.koneksi() as conn:
            row = conn.execute(
                "SELECT id_produk, jenis, nama, harga, stok FROM produk WHERE id_produk = ?",
                (id_produk,)
            ).fetchone()
        if row is None:
            raise ProdukTidakDitemukanError("Produk tidak ditemukan.")
        return buat_objek_produk(row[0], row[1], row[2], row[3], row[4])

    def ubah_produk(self, id_produk, jenis, nama, harga, stok):
        with self.koneksi() as conn:
            cursor = conn.execute(
                "UPDATE produk SET jenis=?, nama=?, harga=?, stok=? WHERE id_produk=?",
                (jenis, nama, harga, stok, id_produk)
            )
            if cursor.rowcount == 0:
                raise ProdukTidakDitemukanError("Produk yang akan diubah tidak ditemukan.")

    def hapus_produk(self, id_produk):
        with self.koneksi() as conn:
            cursor = conn.execute("DELETE FROM produk WHERE id_produk=?", (id_produk,))
            if cursor.rowcount == 0:
                raise ProdukTidakDitemukanError("Produk yang akan dihapus tidak ditemukan.")

    def simpan_transaksi(self, produk, jumlah, total):
        with self.koneksi() as conn:
            conn.execute(
                "INSERT INTO transaksi (id_produk, nama_produk, jenis, jumlah, total) VALUES (?, ?, ?, ?, ?)",
                (produk.id_produk, produk.nama, produk.__class__.__name__, jumlah, total)
            )
            conn.execute("UPDATE produk SET stok = stok - ? WHERE id_produk = ?", (jumlah, produk.id_produk))

    def tampil_transaksi(self):
        with self.koneksi() as conn:
            return conn.execute(
                "SELECT id_transaksi, nama_produk, jenis, jumlah, total, tanggal "
                "FROM transaksi ORDER BY id_transaksi DESC"
            ).fetchall()
