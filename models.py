"""
models.py - Kelas dan konstanta untuk DANA-LITE
"""
import random
from datetime import datetime

# Konstanta Program
MAX_COBA_AUTENTIKASI = 3

# Data Daftar Bank dan Provider
DAFTAR_BANK = [
    "BRI (Bank Rakyat Indonesia)", "BCA (Bank Central Asia)",
    "BNI (Bank Negara Indonesia)", "Mandiri (Bank Mandiri)",
    "CIMB Niaga", "BTPN (Bank Tabungan Pensiunan Nasional)",
    "Permata Bank", "BTN (Bank Tabungan Negara)"
]

DAFTAR_PROVIDER = [
    "Telkomsel", "Indosat Ooredoo",
    "XL Axiata", "Tri (3)",
    "Smartfren"
]

# --- DATA E-WALLET & GERAI RITEL ---
DAFTAR_EWALLET = [
    "GoPay", "OVO", "ShopeePay"
]

DAFTAR_GERAI_RITEL = [
    "Indomaret", "Alfamart" 
]

# Data Listrik Awal (Tidak digunakan karena fitur Listrik dihapus)
SIMULASI_TAGIHAN_LISTRIK_AWAL = [
    ("5432109876", "Budi Santoso", random.randint(150000, 300000)),
    ("1234567890", "Ani Wijaya", random.randint(200000, 450000)),
    ("9876543210", "Citra Dewi", random.randint(100000, 250000))
]


class AkunDompetDigital:
    """Kelas untuk mengelola data dan logika bisnis akun dompet digital."""
    
    def __init__(self, email, pin, saldo_awal):
        self.email = email
        self.__pin = pin
        self.saldo = saldo_awal
        self.riwayat_transaksi = []
        
        self.nama_lengkap = None
        self.tanggal_lahir = None 
        self.umur = None
        self.nomor_hp = None

    def verifikasi_pin(self, pin_input):
        return pin_input == self.__pin

    def catat_transaksi(self, jenis, nominal, admin_fee, keterangan, status="SUKSES"):
        """Mencatat transaksi ke riwayat."""
        id_transaksi = self._generate_transaksi_id(jenis)
        self.riwayat_transaksi.append({
            'id': id_transaksi,
            'waktu': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'jenis': jenis,
            'nominal': nominal,
            'admin_fee': admin_fee,
            'keterangan': keterangan,
            'status': status
        })

    def _generate_transaksi_id(self, jenis):
        """Generate ID transaksi dengan format TRX-JENIS-TIMESTAMP."""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        jenis_code = ''.join([c.upper() for c in jenis.split()[0][:3]])
        return f"TRX-{jenis_code}-{timestamp}"

    def kurangi_saldo(self, nominal):
        """Kurangi saldo akun."""
        self.saldo -= nominal

    def tambah_saldo(self, nominal):
        """Tambah saldo akun."""
        self.saldo += nominal

    def tarik_saldo(self, nominal, admin_fee=0):
        """Tarik saldo akun (untuk transaksi keluar)."""
        total_biaya = nominal + admin_fee
        if self.saldo >= total_biaya:
            self.saldo -= total_biaya
            return True
        return False

    def tampilkan_profil(self):
        """Menampilkan profil akun."""
        print("\n==================================")
        print("👤 PROFIL AKUN")
        print("==================================")
        print(f"Email: {self.email}")
        print(f"Nama Lengkap: {self.nama_lengkap if self.nama_lengkap else 'Belum diisi'}")
        print(f"Tanggal Lahir: {self.tanggal_lahir if self.tanggal_lahir else 'Belum diisi'}")
        if self.umur is not None:
            print(f"Umur: {self.umur} tahun")
        print("==================================")
