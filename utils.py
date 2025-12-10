"""
utils.py - Utility functions untuk DANA-LITE
"""
from datetime import datetime


def format_rupiah(angka):
    """Memformat angka integer/float ke string format Rupiah (Rp X.XXX.XXX)"""
    s = str(int(angka))
    result = ""
    for i, digit in enumerate(reversed(s)):
        if i > 0 and i % 3 == 0:
            result += "."
        result += digit
    return "Rp " + result[::-1]


def hitung_umur(tanggal_lahir_str):
    """Menghitung umur berdasarkan tanggal lahir (DD-MM-YYYY)."""
    try:
        tgl_lahir = datetime.strptime(tanggal_lahir_str, "%d-%m-%Y")
        tgl_sekarang = datetime.now()
        umur = tgl_sekarang.year - tgl_lahir.year
        if (tgl_sekarang.month, tgl_sekarang.day) < (tgl_lahir.month, tgl_lahir.day):
            umur -= 1
        return umur, None
    except ValueError:
        return 0, "Format tanggal tidak valid. Gunakan DD-MM-YYYY."
    except Exception as e:
        return 0, f"Terjadi kesalahan: {e}"


def validasi_format_tanggal(tanggal_str):
    """Memvalidasi format tanggal DD-MM-YYYY."""
    try:
        datetime.strptime(tanggal_str, "%d-%m-%Y")
        return True, None
    except ValueError:
        return False, "Format harus DD-MM-YYYY (contoh: 31-12-1990)."


def validasi_nominal(nominal_str, min_nominal=0, max_nominal=None):
    """Memvalidasi nominal transaksi."""
    try:
        nominal = int(nominal_str)
        if nominal <= min_nominal:
            return None, f"Nominal harus lebih dari {format_rupiah(min_nominal)}."
        if max_nominal and nominal > max_nominal:
            return None, f"Nominal tidak boleh lebih dari {format_rupiah(max_nominal)}."
        return nominal, None
    except ValueError:
        return None, "Nominal harus berupa angka."


def validasi_email(email):
    """Validasi format email sederhana."""
    return "@" in email and "." in email


def tampilkan_list_pilihan(judul, daftar):
    """Helper untuk menampilkan daftar pilihan."""
    print(f"\n{judul}")
    for i, item in enumerate(daftar, 1):
        print(f"{i}. {item}")
