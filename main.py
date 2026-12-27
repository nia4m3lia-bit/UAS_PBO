import tkinter as tk
from tkinter import ttk, messagebox
from models import ProdukMakanan, ProdukKemasan
from database import Database
from exceptions import ValidasiProdukError, StokTidakCukupError, ProdukTidakDitemukanError


class AplikasiUMKM(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("UMKM POS - Sistem Kasir dan Katalog Produk")
        self.geometry("1050x720")
        self.minsize(900, 620)
        self.db = Database()
        self.daftar_produk = []
        self.id_terpilih = None
        self.buat_tampilan()
        self.muat_produk()
        self.muat_transaksi()

    def buat_tampilan(self):
        self.configure(bg="#f4f6f8")
        judul = tk.Label(self, text="UMKM POS", font=("Segoe UI", 22, "bold"),
                         bg="#172554", fg="white", pady=14)
        judul.pack(fill="x")
        tk.Label(self, text="Pengelolaan Produk dan Transaksi Penjualan",
                 font=("Segoe UI", 10), bg="#f4f6f8", fg="#475569").pack(pady=(7, 2))

        form = ttk.LabelFrame(self, text="Form Data Produk", padding=12)
        form.pack(fill="x", padx=16, pady=10)
        ttk.Label(form, text="Jenis Produk").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.jenis_var = tk.StringVar(value="Makanan")
        self.jenis_box = ttk.Combobox(form, textvariable=self.jenis_var,
                                      values=["Makanan", "Kemasan"], state="readonly", width=18)
        self.jenis_box.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        ttk.Label(form, text="Nama Produk").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.nama_entry = ttk.Entry(form, width=25)
        self.nama_entry.grid(row=0, column=3, padx=5, pady=5, sticky="ew")
        ttk.Label(form, text="Harga (Rp)").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.harga_entry = ttk.Entry(form)
        self.harga_entry.grid(row=1, column=1, padx=5, pady=5, sticky="ew")
        ttk.Label(form, text="Stok").grid(row=1, column=2, sticky="w", padx=5, pady=5)
        self.stok_entry = ttk.Entry(form)
        self.stok_entry.grid(row=1, column=3, padx=5, pady=5, sticky="ew")
        for col in range(4):
            form.columnconfigure(col, weight=1)

        tombol = ttk.Frame(form)
        tombol.grid(row=2, column=0, columnspan=4, sticky="w", pady=(10, 0))
        ttk.Button(tombol, text="Tambah", command=self.tambah_produk).pack(side="left", padx=3)
        ttk.Button(tombol, text="Ubah", command=self.ubah_produk).pack(side="left", padx=3)
        ttk.Button(tombol, text="Hapus", command=self.hapus_produk).pack(side="left", padx=3)
        ttk.Button(tombol, text="Bersihkan", command=self.bersihkan_form).pack(side="left", padx=3)

        area = ttk.LabelFrame(self, text="Daftar Produk (pilih satu baris untuk mengubah/menghapus/menjual)", padding=10)
        area.pack(fill="both", expand=True, padx=16, pady=7)
        kolom = ("id", "jenis", "nama", "harga", "stok")
        self.tabel = ttk.Treeview(area, columns=kolom, show="headings", height=8)
        for key, label, width in [("id", "ID", 55), ("jenis", "Jenis", 120),
                                  ("nama", "Nama Produk", 300), ("harga", "Harga", 150), ("stok", "Stok", 90)]:
            self.tabel.heading(key, text=label)
            self.tabel.column(key, width=width, anchor="center" if key != "nama" else "w")
        scroll = ttk.Scrollbar(area, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=scroll.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.tabel.bind("<<TreeviewSelect>>", self.pilih_produk)

        jual = ttk.LabelFrame(self, text="Proses Penjualan", padding=10)
        jual.pack(fill="x", padx=16, pady=7)
        ttk.Label(jual, text="Jumlah beli:").pack(side="left", padx=5)
        self.jumlah_entry = ttk.Entry(jual, width=10)
        self.jumlah_entry.pack(side="left", padx=5)
        ttk.Button(jual, text="Proses Penjualan", command=self.proses_penjualan).pack(side="left", padx=8)
        ttk.Label(jual, text="Makanan: diskon 10% jika subtotal ≥ Rp50.000 | Kemasan: pajak simulasi 11%",
                  foreground="#475569").pack(side="left", padx=12)

        riwayat = ttk.LabelFrame(self, text="Riwayat Transaksi", padding=10)
        riwayat.pack(fill="both", expand=True, padx=16, pady=(7, 14))
        cols = ("id", "nama", "jenis", "jumlah", "total", "tanggal")
        self.tabel_transaksi = ttk.Treeview(riwayat, columns=cols, show="headings", height=5)
        labels = [("id", "ID"), ("nama", "Produk"), ("jenis", "Jenis"),
                  ("jumlah", "Jumlah"), ("total", "Total"), ("tanggal", "Tanggal")]
        for key, label in labels:
            self.tabel_transaksi.heading(key, text=label)
            self.tabel_transaksi.column(key, width=130, anchor="center")
        self.tabel_transaksi.pack(fill="both", expand=True)

    def baca_form(self):
        jenis = self.jenis_var.get()
        nama = self.nama_entry.get().strip()
        harga_teks = self.harga_entry.get().strip()
        stok_teks = self.stok_entry.get().strip()
        if not nama or not harga_teks or not stok_teks:
            raise ValidasiProdukError("Semua kolom produk wajib diisi.")
        try:
            harga = float(harga_teks)
            stok = int(stok_teks)
        except ValueError:
            raise ValidasiProdukError("Harga harus angka dan stok harus bilangan bulat.")
        # Membuat objek model untuk menjalankan validasi encapsulation pada setter.
        if jenis == "Makanan":
            ProdukMakanan(self.id_terpilih, nama, harga, stok)
        else:
            ProdukKemasan(self.id_terpilih, nama, harga, stok)
        return jenis, nama, harga, stok

    def tambah_produk(self):
        try:
            data = self.baca_form()
            self.db.tambah_produk(*data)
        except (ValidasiProdukError, ValueError) as error:
            messagebox.showerror("Input tidak valid", str(error))
        except Exception as error:
            messagebox.showerror("Kesalahan", f"Data gagal disimpan: {error}")
        else:
            messagebox.showinfo("Berhasil", "Produk berhasil ditambahkan.")
            self.bersihkan_form()
            self.muat_produk()
        finally:
            self.nama_entry.focus_set()

    def ubah_produk(self):
        if self.id_terpilih is None:
            messagebox.showwarning("Peringatan", "Pilih produk pada tabel terlebih dahulu.")
            return
        try:
            data = self.baca_form()
            self.db.ubah_produk(self.id_terpilih, *data)
        except (ValidasiProdukError, ProdukTidakDitemukanError, ValueError) as error:
            messagebox.showerror("Gagal mengubah", str(error))
        except Exception as error:
            messagebox.showerror("Kesalahan", str(error))
        else:
            messagebox.showinfo("Berhasil", "Data produk berhasil diubah.")
            self.bersihkan_form()
            self.muat_produk()
        finally:
            self.nama_entry.focus_set()

    def hapus_produk(self):
        if self.id_terpilih is None:
            messagebox.showwarning("Peringatan", "Pilih produk yang ingin dihapus.")
            return
        if not messagebox.askyesno("Konfirmasi", "Yakin ingin menghapus produk ini?"):
            return
        try:
            self.db.hapus_produk(self.id_terpilih)
        except ProdukTidakDitemukanError as error:
            messagebox.showerror("Gagal menghapus", str(error))
        except Exception as error:
            messagebox.showerror("Kesalahan", str(error))
        else:
            messagebox.showinfo("Berhasil", "Produk berhasil dihapus.")
            self.bersihkan_form()
            self.muat_produk()
        finally:
            self.nama_entry.focus_set()

    def pilih_produk(self, _event=None):
        pilihan = self.tabel.selection()
        if not pilihan:
            return
        nilai = self.tabel.item(pilihan[0], "values")
        self.id_terpilih = int(nilai[0])
        self.jenis_var.set(nilai[1])
        self.nama_entry.delete(0, tk.END)
        self.nama_entry.insert(0, nilai[2])
        self.harga_entry.delete(0, tk.END)
        self.harga_entry.insert(0, nilai[3])
        self.stok_entry.delete(0, tk.END)
        self.stok_entry.insert(0, nilai[4])

    def bersihkan_form(self):
        self.id_terpilih = None
        self.jenis_var.set("Makanan")
        for entry in (self.nama_entry, self.harga_entry, self.stok_entry, self.jumlah_entry):
            entry.delete(0, tk.END)
        for item in self.tabel.selection():
            self.tabel.selection_remove(item)

    def muat_produk(self):
        for item in self.tabel.get_children():
            self.tabel.delete(item)
        self.daftar_produk = self.db.tampil_produk()
        for produk in self.daftar_produk:
            jenis = "Makanan" if isinstance(produk, ProdukMakanan) else "Kemasan"
            self.tabel.insert("", "end", values=(produk.id_produk, jenis, produk.nama,
                                                   f"{produk.harga:.0f}", produk.stok))

    def proses_penjualan(self):
        if self.id_terpilih is None:
            messagebox.showwarning("Peringatan", "Pilih produk yang akan dijual pada tabel.")
            return
        try:
            jumlah = int(self.jumlah_entry.get())
            produk = self.db.ambil_produk(self.id_terpilih)
            total = produk.hitung_harga(jumlah)  # Polymorphism: hasil sesuai subclass.
            produk.kurangi_stok(jumlah)
            self.db.simpan_transaksi(produk, jumlah, total)
        except (ValueError, ValidasiProdukError, StokTidakCukupError,
                ProdukTidakDitemukanError) as error:
            messagebox.showerror("Transaksi gagal", str(error))
        except Exception as error:
            messagebox.showerror("Kesalahan", f"Transaksi gagal: {error}")
        else:
            messagebox.showinfo("Transaksi berhasil", f"Total pembayaran: Rp{total:,.0f}")
            self.bersihkan_form()
            self.muat_produk()
            self.muat_transaksi()
        finally:
            self.jumlah_entry.delete(0, tk.END)

    def muat_transaksi(self):
        for item in self.tabel_transaksi.get_children():
            self.tabel_transaksi.delete(item)
        for row in self.db.tampil_transaksi():
            self.tabel_transaksi.insert("", "end", values=(row[0], row[1], row[2],
                                                              row[3], f"Rp{row[4]:,.0f}", row[5]))


if __name__ == "__main__":
    aplikasi = AplikasiUMKM()
    aplikasi.mainloop()
