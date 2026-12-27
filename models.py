from abc import ABC, abstractmethod
from exceptions import ValidasiProdukError, StokTidakCukupError


class Produk(ABC):
    """Kelas induk abstrak untuk semua jenis produk."""

    def __init__(self, id_produk, nama, harga, stok):
        self.__id_produk = id_produk
        self.nama = nama
        self.harga = harga
        self.stok = stok

    @property
    def id_produk(self):
        return self.__id_produk

    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nilai):
        if not isinstance(nilai, str) or not nilai.strip():
            raise ValidasiProdukError("Nama produk tidak boleh kosong.")
        self.__nama = nilai.strip()

    @property
    def harga(self):
        return self.__harga

    @harga.setter
    def harga(self, nilai):
        try:
            nilai = float(nilai)
        except (TypeError, ValueError):
            raise ValidasiProdukError("Harga harus berupa angka.")
        if nilai <= 0:
            raise ValidasiProdukError("Harga harus lebih besar dari nol.")
        self.__harga = nilai

    @property
    def stok(self):
        return self.__stok

    @stok.setter
    def stok(self, nilai):
        try:
            nilai = int(nilai)
        except (TypeError, ValueError):
            raise ValidasiProdukError("Stok harus berupa bilangan bulat.")
        if nilai < 0:
            raise ValidasiProdukError("Stok tidak boleh negatif.")
        self.__stok = nilai

    def kurangi_stok(self, jumlah):
        if jumlah <= 0:
            raise ValidasiProdukError("Jumlah pembelian harus lebih dari nol.")
        if jumlah > self.stok:
            raise StokTidakCukupError(
                f"Stok {self.nama} hanya {self.stok}, tidak cukup untuk membeli {jumlah}."
            )
        self.stok -= jumlah

    @abstractmethod
    def hitung_harga(self, jumlah):
        """Menghitung total harga sesuai aturan masing-masing subclass."""
        raise NotImplementedError

    def __str__(self):
        return f"{self.nama} ({self.__class__.__name__}) - Rp{self.harga:,.0f} | Stok: {self.stok}"


class ProdukMakanan(Produk):
    """Produk makanan mendapat diskon 10% jika subtotal minimal Rp50.000."""

    def __init__(self, id_produk, nama, harga, stok):
        super().__init__(id_produk, nama, harga, stok)

    def hitung_harga(self, jumlah):
        if jumlah <= 0:
            raise ValidasiProdukError("Jumlah pembelian harus lebih dari nol.")
        subtotal = self.harga * jumlah
        diskon = subtotal * 0.10 if subtotal >= 50000 else 0
        return subtotal - diskon


class ProdukKemasan(Produk):
    """Produk kemasan dikenai pajak simulasi 11%."""

    def __init__(self, id_produk, nama, harga, stok):
        super().__init__(id_produk, nama, harga, stok)

    def hitung_harga(self, jumlah):
        if jumlah <= 0:
            raise ValidasiProdukError("Jumlah pembelian harus lebih dari nol.")
        subtotal = self.harga * jumlah
        pajak = subtotal * 0.11
        return subtotal + pajak


def buat_objek_produk(id_produk, jenis, nama, harga, stok):
    """Factory sederhana agar data database menjadi objek subclass yang tepat."""
    if jenis == "Makanan":
        return ProdukMakanan(id_produk, nama, harga, stok)
    if jenis == "Kemasan":
        return ProdukKemasan(id_produk, nama, harga, stok)
    raise ValidasiProdukError("Jenis produk tidak dikenal.")
