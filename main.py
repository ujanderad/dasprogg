"""
DANA-LITE: Digital Wallet Application
Main program file - menggunakan modules models dan utils
"""

import sys
import os

# Tambahkan path untuk import modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models import *
from utils import *
from datetime import datetime
import copy
import random
import uuid

# =======================================================
# FUNGSI PENDAFTARAN & LOGIN
# =======================================================

def registrasi_awal_ui():
    """Tampilan awal untuk registrasi atau login."""
    while True:
        print("\n======================================")
        print("       💳 APLIKASI DANA-LITE 💳      ")
        print("======================================")
        print("Selamat datang! Silakan pilih:")
        print("1. Registrasi Akun Baru")
        print("2. Login ke Akun Existing")
        print("3. Keluar")
        print("======================================")
        
        pilihan = input("Masukkan pilihan Anda (1-3): ").strip()
        
        if pilihan == '1':
            return registrasi_akun_baru()
        elif pilihan == '2':
            return login_akun_existing()
        elif pilihan == '3':
            print("\n👋 Terima kasih. Sampai jumpa!")
            exit()
        else:
            print("❌ Pilihan tidak valid.")

def registrasi_akun_baru():
    """Proses registrasi akun baru."""
    print("\n======================================")
    print("    📝 FORMULIR REGISTRASI AKUN BARU")
    print("======================================")
    
    # Input Email
    while True:
        email = input("Buat Email (Contoh: saya@gmail.com): ").strip()
        if "@" in email and "." in email:
            break
        print("❌ Email tidak valid.")
    
    # Input PIN
    while True:
        pin = input("Masukkan PIN 6 digit: ").strip()
        if len(pin) == 6 and pin.isdigit():
            break
        print("❌ PIN harus 6 digit angka.")
    
    # Buat akun dengan saldo awal 0
    akun = AkunDompetDigital(email, pin, 0)
    print(f"\n✅ Registrasi berhasil! Email: {email}")
    return akun

def login_akun_existing():
    """Proses login ke akun existing."""
    print("\n======================================")
    print("         🔐 LOGIN KE AKUN")
    print("======================================")
    
    email = input("Masukkan Email: ").strip()
    pin = input("Masukkan PIN: ").strip()
    
    # Untuk simulasi, buat akun dengan kredensial yang sama
    akun = AkunDompetDigital(email, pin, 100000)  # saldo simulasi
    print(f"\n✅ Login berhasil! Selamat datang, {email}!")
    return akun

def login_ui(akun):
    """Tampilan login - verifikasi PIN untuk setiap sesi."""
    print("\n======================================")
    print("         🔐 VERIFIKASI PIN SESI")
    print("======================================")
    print(f"Email: {akun.email}")
    
    for i in range(MAX_COBA_AUTENTIKASI):
        pin_input = input(f"Masukkan PIN Anda ({i+1}/{MAX_COBA_AUTENTIKASI}): ").strip()
        if akun.verifikasi_pin(pin_input):
            print("✅ PIN benar. Masuk ke aplikasi...\n")
            return True
        
        if i < MAX_COBA_AUTENTIKASI - 1:
            print(f"❌ PIN salah. Coba lagi.")
        else:
            print("\n❌ PIN salah 3 kali. Akun terkunci sementara.")
            return False

def setup_profil_ui(akun):
    """Tampilan pengisian profil lengkap."""
    print("\n======================================")
    print("     📋 LENGKAPI PROFIL ANDA")
    print("======================================")
    
    # Nama Lengkap
    nama_lengkap = input("Masukkan nama lengkap: ").strip()
    if not nama_lengkap:
        print("❌ Nama tidak boleh kosong.")
        return
    akun.nama_lengkap = nama_lengkap
    
    # Tanggal Lahir
    while True:
        tgl_lahir = input("Masukkan tanggal lahir (DD-MM-YYYY): ").strip()
        valid, msg = validasi_format_tanggal(tgl_lahir)
        if valid:
            akun.tanggal_lahir = tgl_lahir
            akun.umur = hitung_umur(tgl_lahir)[0]
            break
        print(f"❌ {msg}")
    
    # Nomor HP
    while True:
        nomor_hp = input("Masukkan nomor HP (10-13 digit): ").strip()
        if nomor_hp.isdigit() and 10 <= len(nomor_hp) <= 13:
            akun.nomor_hp = nomor_hp
            break
        print("❌ Nomor HP tidak valid.")
    
    print("\n✅ Profil lengkap! Sekarang Anda bisa melakukan transaksi.")

def tampilkan_profil_ui(akun):
    """Tampilkan dan edit profil pengguna."""
    print("\n======================================")
    print("        👤 PROFIL PENGGUNA")
    print("======================================")
    print(f"Email:          {akun.email}")
    print(f"Nama Lengkap:   {akun.nama_lengkap if akun.nama_lengkap else 'Belum diisi'}")
    print(f"Tanggal Lahir:  {akun.tanggal_lahir if akun.tanggal_lahir else 'Belum diisi'}")
    print(f"Umur:           {akun.umur if akun.umur else 'Belum diisi'}")
    print(f"Nomor HP:       {getattr(akun, 'nomor_hp', 'Belum diisi')}")
    print(f"Saldo:          {format_rupiah(akun.saldo)}")
    print("======================================")
    lanjut_transaksi_opsi()

# =======================================================
# FUNGSI HANDLER TRANSAKSI
# =======================================================

def isi_saldo_handler(akun):
    """Handler untuk fitur Isi Saldo (Top Up)."""
    print("\n==================================")
    print("      💰 ISI SALDO (TOP UP)       ")
    print("==================================")
    
    print("Pilih metode Top Up:")
    print("1. Transfer dari Bank (Virtual Account)")
    print("2. Transfer dari E-Wallet Lain")
    print("0. Kembali")
    print("----------------------------------")
    
    while True:
        pilihan = input("Masukkan pilihan Anda (0-2): ").strip()
        if pilihan == '1':
            print("\n--- Transfer dari Bank ---")
            print("Virtual Account untuk DANA-LITE:")
            print(f"  BNI: 1234567890123456")
            print(f"  Mandiri: 1234567890123")
            print(f"  BCA: 1234567890123")
            nominal = input("Masukkan nominal Top Up (Rp): ").strip()
            try:
                nominal = float(nominal)
                if nominal > 0:
                    akun.tambah_saldo(nominal)
                    print(f"\n✅ Top Up sukses! Saldo ditambah {format_rupiah(nominal)}")
                    akun.catat_transaksi("Top Up", nominal, 0, "Transfer dari Bank")
                    lanjut_transaksi_opsi()
                    return
                else:
                    print("❌ Nominal harus lebih dari 0.")
            except ValueError:
                print("❌ Input tidak valid.")
            
        elif pilihan == '2':
            print("\n--- Transfer dari E-Wallet Lain ---")
            nominal = input("Masukkan nominal Top Up (Rp): ").strip()
            try:
                nominal = float(nominal)
                if nominal > 0:
                    akun.tambah_saldo(nominal)
                    print(f"\n✅ Top Up sukses! Saldo ditambah {format_rupiah(nominal)}")
                    akun.catat_transaksi("Top Up", nominal, 0, "Transfer dari E-Wallet")
                    lanjut_transaksi_opsi()
                    return
                else:
                    print("❌ Nominal harus lebih dari 0.")
            except ValueError:
                print("❌ Input tidak valid.")
                
        elif pilihan == '0':
            print("\n🏠 Membatalkan Top Up. Kembali ke Menu Utama.")
            return
        else:
            print("❌ Pilihan tidak valid.")

def transfer_handler(akun):
    """Handler untuk fitur Transfer ke Bank."""
    print("\n==================================")
    print("      💳 TRANSFER KE BANK        ")
    print("==================================")
    
    print("\n--- Pilih Bank Tujuan ---")
    for i, bank in enumerate(DAFTAR_BANK):
        print(f"{i+1}. {bank}")
    print(f"0. Kembali")
        
    while True:
        try:
            pilihan_str = input(f"Masukkan nomor Bank tujuan (0-{len(DAFTAR_BANK)}): ").strip()
            
            if pilihan_str == '0':
                print("\n🏠 Membatalkan Transfer. Kembali ke Menu Utama.")
                return 

            pilihan_bank = int(pilihan_str)
            
            if 1 <= pilihan_bank <= len(DAFTAR_BANK):
                bank_tujuan = DAFTAR_BANK[pilihan_bank - 1]
                print(f"✅ Anda memilih: {bank_tujuan}")
                break
            print("❌ Pilihan bank tidak valid.")
        except ValueError:
            print("❌ Input tidak valid. Masukkan angka.")
    
    while True:
        rekening = input("Masukkan nomor rekening tujuan (10 digit): ").strip()
        if len(rekening) >= 8 and rekening.isdigit():
            nama_penerima = "S. P. Hartono"
            print(f"Verifikasi ke: {bank_tujuan}. Hasil: Akun atas nama **{nama_penerima}** (Simulasi)")
            break
        print("❌ Nomor rekening minimal 8 digit angka.")

    MIN_TRANSFER = 10000
    while True:
        try:
            jumlah = float(input(f"Masukkan jumlah transfer (Rp, Min {format_rupiah(MIN_TRANSFER)}): "))
            if jumlah < MIN_TRANSFER:
                print(f"❌ Minimal transfer adalah {format_rupiah(MIN_TRANSFER)}.")
                continue
            break
        except ValueError:
            print("❌ Input tidak valid. Masukkan angka.")

    ADMIN_FEE = 2500 if jumlah <= 100000 else 5000
    admin = ADMIN_FEE
    total_biaya = jumlah + admin

    print("\nRingkasan Transfer:")
    print(f"  Bank Tujuan:     {bank_tujuan}")
    print(f"  Rekening Tujuan: {rekening}")
    print(f"  Jumlah Transfer: {format_rupiah(jumlah)}")
    print(f"  Biaya Admin:     {format_rupiah(admin)}")
    print(f"  Total Pengurangan Saldo: {format_rupiah(total_biaya)}")

    if akun.saldo < total_biaya:
        print(f"\n❌ Saldo tidak mencukupi. Total biaya adalah {format_rupiah(total_biaya)}.")
        lanjut_transaksi_opsi()
        return

    if not verifikasi_pin_transaksi(akun, f"Transfer {format_rupiah(jumlah)} (Total Biaya {format_rupiah(total_biaya)})"):
        return

    berhasil = akun.tarik_saldo(jumlah, admin)

    if berhasil:
        keterangan = f"Transfer ke {bank_tujuan} Rek. {rekening}"
        akun.catat_transaksi("Transfer", jumlah, admin, keterangan)

        print("\n==================================")
        print("      ✅ TRANSFER SUKSES!         ")
        print("==================================")
        print(f"Waktu Transaksi: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"ID Transaksi:    {akun.riwayat_transaksi[-1]['id']}")
        print(f"Bank Tujuan:     {bank_tujuan}")
        print(f"Rekening Tujuan: {rekening}")
        print(f"Jumlah Transfer: {format_rupiah(jumlah)}")
        print(f"Biaya Admin:     {format_rupiah(admin)}")
        print(f"Total Biaya:     {format_rupiah(total_biaya)}")
        print("----------------------------------")
        print(f"SALDO TERSISA:   {format_rupiah(akun.saldo)}")
        print("==================================")

    lanjut_transaksi_opsi()

def transfer_ewallet_handler(akun):
    """Handler untuk fitur Transfer ke E-Wallet."""
    print("\n==================================")
    print("    💬 TRANSFER KE E-WALLET      ")
    print("==================================")
    
    print("\n--- Pilih E-Wallet Tujuan ---")
    for i, ewallet in enumerate(DAFTAR_EWALLET):
        print(f"{i+1}. {ewallet}")
    print(f"0. Kembali")
        
    while True:
        try:
            pilihan_str = input(f"Masukkan nomor E-Wallet tujuan (0-{len(DAFTAR_EWALLET)}): ").strip()
            
            if pilihan_str == '0':
                print("\n🏠 Membatalkan Transfer. Kembali ke Menu Utama.")
                return 

            pilihan_ewallet = int(pilihan_str)
            
            if 1 <= pilihan_ewallet <= len(DAFTAR_EWALLET):
                ewallet_tujuan = DAFTAR_EWALLET[pilihan_ewallet - 1]
                print(f"✅ Anda memilih: {ewallet_tujuan}")
                break
            print("❌ Pilihan e-wallet tidak valid.")
        except ValueError:
            print("❌ Input tidak valid. Masukkan angka.")

    while True:
        nomor_ewallet = input("Masukkan nomor E-Wallet tujuan (10-13 digit): ").strip()
        if nomor_ewallet.isdigit() and 10 <= len(nomor_ewallet) <= 13:
            break
        print("❌ Nomor E-Wallet tidak valid.")

    MIN_TRANSFER = 10000
    while True:
        try:
            jumlah = float(input(f"Masukkan jumlah transfer (Rp, Min {format_rupiah(MIN_TRANSFER)}): "))
            if jumlah < MIN_TRANSFER:
                print(f"❌ Minimal transfer adalah {format_rupiah(MIN_TRANSFER)}.")
                continue
            break
        except ValueError:
            print("❌ Input tidak valid. Masukkan angka.")

    ADMIN_FEE = 1500
    admin = ADMIN_FEE
    total_biaya = jumlah + admin

    print("\nRingkasan Transfer E-Wallet:")
    print(f"  E-Wallet Tujuan: {ewallet_tujuan}")
    print(f"  Nomor E-Wallet:  {nomor_ewallet}")
    print(f"  Jumlah Transfer: {format_rupiah(jumlah)}")
    print(f"  Biaya Admin:     {format_rupiah(admin)}")
    print(f"  Total Pengurangan Saldo: {format_rupiah(total_biaya)}")

    if akun.saldo < total_biaya:
        print(f"\n❌ Saldo tidak mencukupi. Total biaya adalah {format_rupiah(total_biaya)}.")
        lanjut_transaksi_opsi()
        return

    if not verifikasi_pin_transaksi(akun, f"Transfer {format_rupiah(jumlah)} (Total Biaya {format_rupiah(total_biaya)})"):
        return

    berhasil = akun.tarik_saldo(jumlah, admin)

    if berhasil:
        keterangan = f"Transfer ke {ewallet_tujuan} ({nomor_ewallet})"
        akun.catat_transaksi("Transfer E-Wallet", jumlah, admin, keterangan)

        print("\n==================================")
        print("  ✅ TRANSFER E-WALLET SUKSES!   ")
        print("==================================")
        print(f"Waktu Transaksi: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"ID Transaksi:    {akun.riwayat_transaksi[-1]['id']}")
        print(f"Tujuan E-Wallet: {ewallet_tujuan}")
        print(f"Nomor E-Wallet:  {nomor_ewallet}")
        print(f"Jumlah Transfer: {format_rupiah(jumlah)}")
        print(f"Biaya Admin:     {format_rupiah(admin)}")
        print(f"Total Biaya:     {format_rupiah(total_biaya)}")
        print("----------------------------------")
        print(f"SALDO TERSISA:   {format_rupiah(akun.saldo)}")
        print("==================================")

    lanjut_transaksi_opsi()

def isi_pulsa_handler(akun):
    """Handler untuk fitur Isi Pulsa."""
    print("\n==================================")
    print("          📶 ISI PULSA           ")
    print("==================================")
    
    # 1. Pilih Provider
    print("\n--- Pilih Provider Pulsa ---")
    for i, provider in enumerate(DAFTAR_PROVIDER):
        print(f"{i+1}. {provider}")
    print(f"0. Kembali")
        
    while True:
        try:
            pilihan_str = input(f"Masukkan nomor Provider Pulsa tujuan (0-{len(DAFTAR_PROVIDER)}): ").strip()
            
            if pilihan_str == '0':
                print("\n🏠 Membatalkan Isi Pulsa. Kembali ke Menu Utama.")
                return 

            pilihan_provider = int(pilihan_str)
            
            if 1 <= pilihan_provider <= len(DAFTAR_PROVIDER):
                provider_terpilih = DAFTAR_PROVIDER[pilihan_provider - 1]
                print(f"✅ Anda memilih: {provider_terpilih}")
                break
            print("❌ Pilihan provider tidak valid.")
        except ValueError:
            print("❌ Input tidak valid. Masukkan angka.")
            
    # 2. Input Nomor Telepon
    while True:
        nomor_telepon = input("Masukkan nomor telepon (Simulasi, 10-13 digit): ").strip()
        if nomor_telepon.isdigit() and 10 <= len(nomor_telepon) <= 13:
            break
        print("❌ Nomor telepon tidak valid.")
        
    # 3. Pilih Nominal
    NOMINAL_PULSA = {
        1: 5000, 2: 10000, 3: 20000, 4: 50000, 5: 100000
    }
    print("\n--- Nominal Pulsa ---")
    for k, v in NOMINAL_PULSA.items():
        print(f"{k}. {format_rupiah(v)}")

    while True:
        try:
            pilihan_nominal = int(input(f"Pilih nominal pulsa (1-{len(NOMINAL_PULSA)}): ").strip())
            if pilihan_nominal in NOMINAL_PULSA:
                nominal = NOMINAL_PULSA[pilihan_nominal]
                break
            print("❌ Pilihan nominal tidak valid.")
        except ValueError:
            print("❌ Input tidak valid. Masukkan angka.")
            
    # Proses Transaksi
    ADMIN_FEE_RATE = 0.03 if nominal <= 10000 else 0.015
    admin = nominal * ADMIN_FEE_RATE
    total_biaya = nominal + admin

    print("\nRingkasan Pembelian Pulsa:")
    print(f"  Provider/Nomor:  {provider_terpilih} / {nomor_telepon}")
    print(f"  Harga Pulsa:     {format_rupiah(nominal)}")
    print(f"  Biaya Admin ({ADMIN_FEE_RATE*100:.1f}%): {format_rupiah(admin)}")
    print(f"  Total Pengurangan Saldo: {format_rupiah(total_biaya)}")

    if akun.saldo < total_biaya:
        print(f"\n❌ Saldo tidak mencukupi. Total biaya adalah {format_rupiah(total_biaya)}.")
        lanjut_transaksi_opsi()
        return

    if not verifikasi_pin_transaksi(akun, f"Pembelian Pulsa {format_rupiah(nominal)} (Total Biaya {format_rupiah(total_biaya)})"):
        return

    berhasil = akun.tarik_saldo(nominal, admin)

    if berhasil:
        keterangan = f"Pembelian Pulsa {format_rupiah(nominal)} {provider_terpilih} ({nomor_telepon})"
        akun.catat_transaksi("Pulsa", nominal, admin, keterangan)

        print("\n==================================")
        print("       ✅ ISI PULSA SUKSES!       ")
        print("==================================")
        print(f"Waktu Transaksi: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"ID Transaksi:    {akun.riwayat_transaksi[-1]['id']}")
        print(f"Provider:        {provider_terpilih}")
        print(f"Nomor Telepon:   {nomor_telepon}")
        print(f"Nominal Pulsa:   {format_rupiah(nominal)}")
        print(f"Biaya Admin:     {format_rupiah(admin)}")
        print(f"Total Biaya:     {format_rupiah(total_biaya)}")
        print("----------------------------------")
        print(f"SALDO TERSISA:   {format_rupiah(akun.saldo)}")
        print("==================================")

    lanjut_transaksi_opsi()

def isi_kuota_handler(akun):
    """Handler untuk fitur Isi Kuota Data."""
    print("\n==================================")
    print("         🌐 ISI KUOTA DATA        ")
    print("==================================")
    
    # 1. Pilih Provider
    print("\n--- Pilih Provider Kuota ---")
    for i, provider in enumerate(DAFTAR_PROVIDER):
        print(f"{i+1}. {provider}")
    print(f"0. Kembali")
        
    while True:
        try:
            pilihan_str = input(f"Masukkan nomor Provider Kuota tujuan (0-{len(DAFTAR_PROVIDER)}): ").strip()
            
            if pilihan_str == '0':
                print("\n🏠 Membatalkan Isi Kuota. Kembali ke Menu Utama.")
                return 

            pilihan_provider = int(pilihan_str)
            
            if 1 <= pilihan_provider <= len(DAFTAR_PROVIDER):
                provider_terpilih = DAFTAR_PROVIDER[pilihan_provider - 1]
                print(f"✅ Anda memilih: {provider_terpilih}")
                break
            print("❌ Pilihan provider tidak valid.")
        except ValueError:
            print("❌ Input tidak valid. Masukkan angka.")
            
    # 2. Input Nomor Telepon
    while True:
        nomor_telepon = input("Masukkan nomor telepon (Simulasi, 10-13 digit): ").strip()
        if nomor_telepon.isdigit() and 10 <= len(nomor_telepon) <= 13:
            break
        print("❌ Nomor telepon tidak valid.")
            
    # 3. Pilih Paket
    PAKET_KUOTA = {
        1: (25000, "5 GB / 30 Hari"), 
        2: (45000, "15 GB / 30 Hari"), 
        3: (80000, "30 GB / 30 Hari")
    }
    print(f"\n--- Paket Kuota Data {provider_terpilih} ---")
    for k, (harga, deskripsi) in PAKET_KUOTA.items():
        print(f"{k}. {format_rupiah(harga)} - {deskripsi}")

    while True:
        try:
            pilihan_paket = int(input(f"Pilih paket kuota (1-{len(PAKET_KUOTA)}): ").strip())
            if pilihan_paket in PAKET_KUOTA:
                nominal, deskripsi_paket = PAKET_KUOTA[pilihan_paket]
                break
            print("❌ Pilihan paket tidak valid.")
        except ValueError:
            print("❌ Input tidak valid. Masukkan angka.")
            
    # Proses Transaksi
    ADMIN_FEE_RATE = 0.025 if nominal > 10000 else 0.015
    admin = nominal * ADMIN_FEE_RATE
    total_biaya = nominal + admin

    print("\nRingkasan Pembelian Kuota:")
    print(f"  Provider/Paket: {provider_terpilih} - {deskripsi_paket}")
    print(f"  Nomor Telepon:  {nomor_telepon}")
    print(f"  Harga Kuota:    {format_rupiah(nominal)}")
    print(f"  Biaya Admin ({ADMIN_FEE_RATE*100:.1f}%): {format_rupiah(admin)}")
    print(f"  Total Pengurangan Saldo: {format_rupiah(total_biaya)}")
    
    if akun.saldo < total_biaya:
        print(f"\n❌ Saldo tidak mencukupi. Total biaya adalah {format_rupiah(total_biaya)}.")
        lanjut_transaksi_opsi()
        return

    if not verifikasi_pin_transaksi(akun, f"Pembelian Kuota {format_rupiah(nominal)} (Total Biaya {format_rupiah(total_biaya)})"):
        return

    berhasil = akun.tarik_saldo(nominal, admin)

    if berhasil:
        keterangan = f"Pembelian Kuota {deskripsi_paket} {provider_terpilih} ({nomor_telepon})"
        akun.catat_transaksi("Kuota", nominal, admin, keterangan)

        print("\n==================================")
        print("      ✅ ISI KUOTA SUKSES!        ")
        print("==================================")
        print(f"Waktu Transaksi: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"ID Transaksi:    {akun.riwayat_transaksi[-1]['id']}")
        print(f"Provider:        {provider_terpilih}")
        print(f"Nomor Telepon:   {nomor_telepon}")
        print(f"Paket Kuota:     {deskripsi_paket}")
        print(f"Harga Beli:      {format_rupiah(nominal)}")
        print(f"Biaya Admin:     {format_rupiah(admin)}")
        print(f"Total Biaya:     {format_rupiah(total_biaya)}")
        print("----------------------------------")
        print(f"SALDO TERSISA:   {format_rupiah(akun.saldo)}")
        print("==================================")

    lanjut_transaksi_opsi()

def tarik_tunai_handler(akun):
    """Handler Tarik Tunai dengan opsi Kembali."""
    print("\n==================================")
    print("        💵 TARIK TUNAI           ")
    print("==================================")
    
    print("Pilih metode Tarik Tunai:")
    print("1. Tarik Tunai via Gerai Ritel (Indomaret/Alfamart)")
    print("2. Tarik Tunai ke Rekening Bank (Seluruh Bank Indonesia)")
    print("0. Kembali ke Menu Utama")
    print("----------------------------------")
    
    while True:
        pilihan_metode = input("Masukkan pilihan Anda (0-2): ").strip()
        if pilihan_metode == '1':
            tarik_tunai_ritel(akun)
            return
        elif pilihan_metode == '2':
            tarik_tunai_bank(akun)
            return
        elif pilihan_metode == '0':
            print("\n🏠 Membatalkan Tarik Tunai. Kembali ke Menu Utama.")
            return
        else:
            print("❌ Pilihan tidak valid. Silakan coba lagi.")

def tarik_tunai_ritel(akun):
    """Logika Tarik Tunai melalui Indomaret/Alfamart."""
    print("\n--- Tarik Tunai via Gerai Ritel ---")
    
    # 1. Pilih Gerai
    for i, gerai in enumerate(DAFTAR_GERAI_RITEL):
        print(f"{i+1}. {gerai}")

    while True:
        try:
            pilihan_gerai = int(input(f"Pilih gerai ritel (1-{len(DAFTAR_GERAI_RITEL)}): ").strip())
            if 1 <= pilihan_gerai <= len(DAFTAR_GERAI_RITEL):
                gerai_terpilih = DAFTAR_GERAI_RITEL[pilihan_gerai - 1]
                print(f"✅ Anda memilih: {gerai_terpilih}")
                break
            print("❌ Pilihan tidak valid.")
        except ValueError:
            print("❌ Input tidak valid. Masukkan angka.")
            
    # Lanjutan transaksi
    MIN_TARIK = 50000
    while True:
        try:
            nominal = float(input(f"Masukkan nominal Tarik Tunai (Rp, Min {format_rupiah(MIN_TARIK)}): "))
            if nominal < MIN_TARIK:
                print(f"❌ Minimal Tarik Tunai adalah {format_rupiah(MIN_TARIK)}.")
                continue
            if nominal % 10000 != 0:
                print("❌ Nominal harus kelipatan Rp 10.000.")
                continue
            break
        except ValueError:
            print("❌ Input tidak valid. Masukkan angka.")

    ADMIN_RITEL = 6500 
    admin = ADMIN_RITEL
    total_biaya = nominal + admin

    print("\nRingkasan Tarik Tunai Ritel:")
    print(f"  Gerai Ritel:     {gerai_terpilih}")
    print(f"  Nominal Tarik:   {format_rupiah(nominal)}")
    print(f"  Biaya Admin:     {format_rupiah(admin)} (Flat)")
    print(f"  Total Pengurangan Saldo: {format_rupiah(total_biaya)}")

    if akun.saldo < total_biaya:
        print(f"\n❌ Saldo tidak mencukupi. Total biaya adalah {format_rupiah(total_biaya)}.")
        lanjut_transaksi_opsi()
        return

    if not verifikasi_pin_transaksi(akun, f"Tarik Tunai di {gerai_terpilih} {format_rupiah(nominal)} (Total Biaya {format_rupiah(total_biaya)})"):
        return

    berhasil = akun.tarik_saldo(nominal, admin)

    if berhasil:
        kode_unik = f"{random.randint(100000, 999999)}{random.randint(1000, 9999)}"
        keterangan = f"Tarik Tunai {format_rupiah(nominal)} via {gerai_terpilih}"
        akun.catat_transaksi("Tarik Tunai", nominal, admin, keterangan)

        print("\n==================================")
        print(f"       ✅ TARIK TUNAI SUKSES!     ")
        print("==================================")
        print(f"Waktu Transaksi: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"ID Transaksi:    {akun.riwayat_transaksi[-1]['id']}")
        print(f"Kode Tarik Tunai: **{kode_unik}** (Tunjukkan ke kasir {gerai_terpilih})")
        print(f"Nominal Tarik:   {format_rupiah(nominal)}")
        print(f"Biaya Admin:     {format_rupiah(admin)}")
        print(f"Total Biaya:     {format_rupiah(total_biaya)}")
        print("----------------------------------")
        print(f"SALDO TERSISA:   {format_rupiah(akun.saldo)}")
        print("==================================")

    lanjut_transaksi_opsi()

def tarik_tunai_bank(akun):
    """Logika Tarik Tunai melalui Transfer ke Rekening Bank."""
    print("\n--- Tarik Tunai ke Rekening Bank ---")
    
    # 1. Pilih Bank
    print("\n--- Pilih Bank Tujuan ---")
    for i, bank in enumerate(DAFTAR_BANK):
        print(f"{i+1}. {bank}")
    print(f"0. Kembali")
        
    while True:
        try:
            pilihan_str = input(f"Masukkan nomor Bank tujuan (0-{len(DAFTAR_BANK)}): ").strip()
            
            if pilihan_str == '0':
                print("\n🏠 Membatalkan Tarik Tunai ke Bank. Kembali ke Menu Utama.")
                return 

            pilihan_bank = int(pilihan_str)
            
            if 1 <= pilihan_bank <= len(DAFTAR_BANK):
                bank_tujuan = DAFTAR_BANK[pilihan_bank - 1]
                print(f"✅ Anda memilih: {bank_tujuan}")
                break
            print("❌ Pilihan bank tidak valid.")
        except ValueError:
            print("❌ Input tidak valid. Masukkan angka.")
    
    # Lanjutan transaksi
    while True:
        rekening = input("Masukkan nomor rekening tujuan (contoh: 123456789, 10 digit): ").strip()
        if len(rekening) >= 8 and rekening.isdigit():
            nama_penerima = "S. P. Hartono" 
            print(f"Memverifikasi ke: {bank_tujuan}. Hasil: Akun atas nama **{nama_penerima}** (Simulasi)")
            break
        print("❌ Nomor rekening minimal 8 digit angka.")

    MIN_TARIK_BANK = 10000
    while True:
        try:
            jumlah = float(input(f"Masukkan jumlah yang ingin ditarik (Rp, Min {format_rupiah(MIN_TARIK_BANK)}): "))
            if jumlah < MIN_TARIK_BANK:
                print(f"❌ Minimal Tarik Tunai ke Bank adalah {format_rupiah(MIN_TARIK_BANK)}.")
                continue
            break
        except ValueError:
            print("❌ Input tidak valid. Masukkan angka.")
            
    ADMIN_FEE_BANK = 2500 
    admin = ADMIN_FEE_BANK
    total_biaya = jumlah + admin

    print("\nRingkasan Tarik Tunai ke Bank:")
    print(f"  Tujuan Bank:     {bank_tujuan}")
    print(f"  Nomor Rekening:  {rekening}")
    print(f"  Nominal Tarik:   {format_rupiah(jumlah)}")
    print(f"  Biaya Admin:     {format_rupiah(admin)} (Flat Transfer)")
    print(f"  Total Pengurangan Saldo: {format_rupiah(total_biaya)}")
    print(f"  Saldo Saat Ini:  {format_rupiah(akun.saldo)}")

    if akun.saldo < total_biaya:
        print(f"\n❌ Saldo tidak mencukupi. Total biaya (Tarik + Admin) adalah {format_rupiah(total_biaya)}.")
        lanjut_transaksi_opsi()
        return

    if not verifikasi_pin_transaksi(akun, f"Tarik Tunai ke Bank {format_rupiah(jumlah)} (Total Biaya {format_rupiah(total_biaya)})"):
        return
        
    berhasil = akun.tarik_saldo(jumlah, admin)
    
    if berhasil:
        keterangan = f"Tarik Tunai ke {bank_tujuan} Rek. {rekening}"
        akun.catat_transaksi("Tarik Tunai", jumlah, admin, keterangan)
        
        print("\n==================================")
        print("       ✅ TARIK TUNAI SUKSES!     ")
        print("==================================")
        print(f"Waktu Transaksi: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"ID Transaksi:    {akun.riwayat_transaksi[-1]['id']}")
        print(f"Penarikan Bank:     {bank_tujuan}")
        print(f"Nomor Rekening:  {rekening}")
        print(f"Nominal Penarikan: {format_rupiah(jumlah)}")
        print(f"Biaya Admin:     {format_rupiah(admin)}")
        print(f"Total Biaya:     {format_rupiah(total_biaya)}")
        print("----------------------------------")
        print(f"SALDO TERSISA:   {format_rupiah(akun.saldo)}")
        print("==================================")
        
    lanjut_transaksi_opsi()

def tampilkan_riwayat_transaksi_ui(akun):
    """Menampilkan semua riwayat transaksi."""
    print("\n==================================")
    print("📊 RIWAYAT TRANSAKSI DANA-LITE")
    print("==================================")
    
    if not akun.riwayat_transaksi:
        print("Riwayat transaksi masih kosong.")
        print("==================================")
        return

    for t in reversed(akun.riwayat_transaksi):
        sign = "[+]" if t['jenis'] == 'Top Up' else "[-]"
        print(f"{sign} {t['jenis']} - ID: {t['id']}")
        print(f"  Waktu: {t['waktu']}")
        nominal_tampil = t['nominal'] + t['admin_fee'] if t['jenis'] != 'Top Up' else t['nominal']
        print(f"  Nominal: {format_rupiah(nominal_tampil)}") 
        print(f"  Keterangan: {t['keterangan']} (Status: {t['status']})")
        if t['admin_fee'] > 0:
            print(f"  Biaya Admin: {format_rupiah(t['admin_fee'])}")
        print("---")
        
    print("==================================")
    lanjut_transaksi_opsi()

def verifikasi_pin_transaksi(akun, jenis_transaksi):
    """Fungsi pembantu untuk verifikasi PIN sebelum transaksi."""
    print(f"\n🔒 Verifikasi PIN diperlukan untuk {jenis_transaksi}.")
    for i in range(MAX_COBA_AUTENTIKASI):
        pin_input = input(f"Masukkan PIN 6 digit Anda (Percobaan {i+1}/{MAX_COBA_AUTENTIKASI}): ").strip()
        if akun.verifikasi_pin(pin_input):
            return True
        print("🚨 PIN Salah. Coba lagi.")
        if i == MAX_COBA_AUTENTIKASI - 1:
            keterangan_gagal = f"Gagal {jenis_transaksi}: PIN Salah"
            akun.catat_transaksi("Gagal", 0, 0, keterangan_gagal, status="GAGAL") 
            print("\n❌ Verifikasi PIN gagal. Transaksi dibatalkan.")
            return False
            
def lanjut_transaksi_opsi():
    """Opsi untuk melanjutkan transaksi atau kembali ke menu utama."""
    print("\nApa yang ingin Anda lakukan selanjutnya?")
    print("1. Lakukan pembayaran/transaksi serupa lagi (Kembali ke Menu Utama)")
    print("2. Kembali ke Menu Utama")
    print("==================================")
    while True:
        pilihan = input("Masukkan pilihan Anda (1/2): ").strip()
        if pilihan in ('1', '2'):
            print("🏠 Kembali ke menu utama...")
            return
        else:
            print("🚨 Pilihan tidak valid.")

# =======================================================
# FUNGSI UTAMA PROGRAM
# =======================================================

def main():
    akun_pengguna = registrasi_awal_ui()

    while True:
        
        if not login_ui(akun_pengguna):
            break 

        if akun_pengguna.nama_lengkap is None:
            setup_profil_ui(akun_pengguna)

        while True:
            
            current_time = datetime.now().strftime("%A, %d %B %Y | %H:%M:%S")
            nama_sapaan = akun_pengguna.nama_lengkap if akun_pengguna.nama_lengkap else "Pengguna DANA-LITE"
            
            print("\n==============================")
            print(f"👋 Selamat Datang, {nama_sapaan}!") 
            print(f"🗓️ {current_time}")
            print("💰 DANA-LITE - Menu Utama")
            print(f"💵 SALDO SAAT INI: {format_rupiah(akun_pengguna.saldo)}") 
            print("------------------------------")
            
            print("1. Isi Saldo (Top Up)")
            print("2. Transfer ke Bank") 
            print("3. Transfer ke E-Wallet")
            print("4. Isi Pulsa")
            print("5. Isi Kuota Data")
            print("6. Tarik Tunai") 
            print("------------------------------")
            
            print("7. Lihat & Edit Profil") 
            print("8. Riwayat Transaksi") 
            print("9. Log Out") 
            print("10. Keluar Program") 
            print("==============================")
            
            pilihan = input("Masukkan pilihan Anda (1-10): ").strip()
            
            if pilihan == '1':
                isi_saldo_handler(akun_pengguna) 
            elif pilihan == '2':
                transfer_handler(akun_pengguna)
            elif pilihan == '3':
                transfer_ewallet_handler(akun_pengguna)
            elif pilihan == '4':
                isi_pulsa_handler(akun_pengguna) 
            elif pilihan == '5':
                isi_kuota_handler(akun_pengguna) 
            elif pilihan == '6':
                tarik_tunai_handler(akun_pengguna)
            elif pilihan == '7':
                tampilkan_profil_ui(akun_pengguna)
            elif pilihan == '8':
                tampilkan_riwayat_transaksi_ui(akun_pengguna)
            elif pilihan == '9':
                print("\n🚪 Anda telah **Log Out**. Silakan Log In kembali untuk melanjutkan.")
                break 
            elif pilihan == '10':
                print("\n👋 Terima kasih telah menggunakan DANA-LITE. Sampai jumpa!")
                return 
            else:
                print("\n🚨 Pilihan tidak valid. Silakan masukkan angka antara 1 dan 10.")

if __name__ == "__main__":
    main()
