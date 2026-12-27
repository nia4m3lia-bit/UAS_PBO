# UMKM POS – Sistem Kasir dan Katalog Produk

Aplikasi desktop Python Tkinter + SQLite untuk mengelola produk dan mencatat transaksi penjualan.

## Fitur
- CRUD produk: tambah, tampil, ubah, hapus.
- Dua jenis produk: Makanan (diskon simulasi 10% untuk subtotal minimal Rp50.000) dan Kemasan (pajak simulasi 11%).
- Proses penjualan, validasi stok, dan riwayat transaksi.
- SQLite membuat database dan tabel secara otomatis.

## Struktur
- `models.py`: ABC, inheritance, polymorphism, encapsulation, property, dan `__str__`.
- `exceptions.py`: custom exception.
- `database.py`: koneksi SQLite dan query.
- `main.py`: GUI Tkinter berbasis class.

## Cara menjalankan
1. Pastikan Python 3 sudah terpasang.
2. Buka terminal pada folder proyek.
3. Jalankan `python main.py`.
4. Database `database/umkm_pos.db` akan dibuat otomatis.

Tkinter dan SQLite umumnya sudah termasuk dalam instalasi Python standar.
