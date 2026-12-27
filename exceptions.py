class ValidasiProdukError(Exception):
    """Kesalahan validasi data produk."""


class StokTidakCukupError(Exception):
    """Dinaikkan ketika stok tidak mencukupi jumlah pembelian."""


class ProdukTidakDitemukanError(Exception):
    """Dinaikkan ketika produk yang dicari tidak ditemukan."""
