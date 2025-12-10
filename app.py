"""
DANA-LITE: Flask Web Application Backend
Main application file with API endpoints
"""

from flask import Flask, request, jsonify, session, send_from_directory
from datetime import datetime, timedelta
import json
import uuid
from functools import wraps
import os


# Setup Flask app dengan proper paths
base_dir = os.path.dirname(os.path.abspath(__file__))
frontend_dir = os.path.join(base_dir, '..', 'frontend')

app = Flask(__name__, static_folder=frontend_dir, static_url_path='/static')
app.secret_key = 'dana-lite-secret-key-2025'

# ========== MODELS & CONSTANTS ==========

MAX_COBA_AUTENTIKASI = 3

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

DAFTAR_EWALLET = [
    "GoPay", "OVO", "ShopeePay"
]

DAFTAR_GERAI_RITEL = [
    "Indomaret", "Alfamart"
]

# In-memory database
users_db = {}
sessions_db = {}

class AkunDompetDigital:
    """Kelas untuk mengelola data dan logika bisnis akun dompet digital."""
    
    def __init__(self, email, pin, saldo_awal=0):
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

    def to_dict(self):
        """Convert akun ke dictionary untuk JSON response."""
        return {
            'email': self.email,
            'nama_lengkap': self.nama_lengkap,
            'tanggal_lahir': self.tanggal_lahir,
            'umur': self.umur,
            'nomor_hp': self.nomor_hp,
            'saldo': self.saldo
        }

# ========== UTILITY FUNCTIONS ==========

def login_required(f):
    """Decorator untuk check login status."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_email' not in session:
            return jsonify({'success': False, 'message': 'Tidak login. Silakan login terlebih dahulu.'}), 401
        return f(*args, **kwargs)
    return decorated_function

def format_rupiah(angka):
    """Format angka ke Rupiah."""
    s = str(int(angka))
    result = ""
    for i, digit in enumerate(reversed(s)):
        if i > 0 and i % 3 == 0:
            result += "."
        result += digit
    return "Rp " + result[::-1]

def hitung_umur(tanggal_lahir_str):
    """Hitung umur dari tanggal lahir (DD-MM-YYYY)."""
    try:
        tgl_lahir = datetime.strptime(tanggal_lahir_str, "%d-%m-%Y")
        tgl_sekarang = datetime.now()
        umur = tgl_sekarang.year - tgl_lahir.year
        if (tgl_sekarang.month, tgl_sekarang.day) < (tgl_lahir.month, tgl_lahir.day):
            umur -= 1
        return umur, None
    except ValueError:
        return None, "Format tanggal tidak valid. Gunakan DD-MM-YYYY."

# ========== API ENDPOINTS ==========

@app.route('/')
def index():
    """Serve halaman login."""
    return send_from_directory(frontend_dir, 'index.html')

@app.route('/dashboard')
def dashboard():
    """Serve halaman dashboard."""
    return send_from_directory(frontend_dir, 'dashboard.html')

@app.route('/api/register', methods=['POST'])
def register():
    """Endpoint registrasi akun baru."""
    data = request.get_json()
    email = data.get('email', '').strip()
    pin = data.get('pin', '').strip()
    
    if not email or '@' not in email or '.' not in email:
        return jsonify({'success': False, 'message': 'Email tidak valid.'}), 400
    
    if len(pin) != 6 or not pin.isdigit():
        return jsonify({'success': False, 'message': 'PIN harus 6 digit angka.'}), 400
    
    if email in users_db:
        return jsonify({'success': False, 'message': 'Email sudah terdaftar.'}), 400
    
    # Create new account
    akun = AkunDompetDigital(email, pin, 100000)  # Saldo awal 100k
    users_db[email] = akun
    
    return jsonify({'success': True, 'message': 'Registrasi berhasil!'}), 201

@app.route('/api/login', methods=['POST'])
def login():
    """Endpoint login."""
    data = request.get_json()
    email = data.get('email', '').strip()
    pin = data.get('pin', '').strip()
    
    if email not in users_db:
        return jsonify({'success': False, 'message': 'Email tidak terdaftar.'}), 404
    
    akun = users_db[email]
    if not akun.verifikasi_pin(pin):
        return jsonify({'success': False, 'message': 'PIN salah.'}), 401
    
    session['user_email'] = email
    session.permanent = True
    app.permanent_session_lifetime = timedelta(hours=24)
    
    return jsonify({
        'success': True,
        'message': 'Login berhasil!',
        'user': akun.to_dict()
    }), 200

@app.route('/api/logout', methods=['POST'])
@login_required
def logout():
    """Endpoint logout."""
    session.clear()
    return jsonify({'success': True, 'message': 'Logout berhasil.'}), 200

@app.route('/api/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """Endpoint get/update profil."""
    email = session.get('user_email')
    akun = users_db.get(email)
    
    if not akun:
        return jsonify({'success': False, 'message': 'Akun tidak ditemukan.'}), 404
    
    if request.method == 'GET':
        return jsonify({
            'success': True,
            'profile': akun.to_dict()
        }), 200
    
    # POST - Update profile
    data = request.get_json()
    akun.nama_lengkap = data.get('nama_lengkap', akun.nama_lengkap)
    akun.tanggal_lahir = data.get('tanggal_lahir', akun.tanggal_lahir)
    akun.nomor_hp = data.get('nomor_hp', akun.nomor_hp)
    
    if akun.tanggal_lahir:
        umur, _ = hitung_umur(akun.tanggal_lahir)
        akun.umur = umur
    
    return jsonify({
        'success': True,
        'message': 'Profil berhasil diperbarui!',
        'profile': akun.to_dict()
    }), 200

@app.route('/api/topup', methods=['POST'])
@login_required
def topup():
    """Endpoint top up saldo."""
    email = session.get('user_email')
    akun = users_db.get(email)
    
    if not akun:
        return jsonify({'success': False, 'message': 'Akun tidak ditemukan.'}), 404
    
    data = request.get_json()
    nominal = data.get('nominal', 0)
    metode = data.get('metode', 'Bank')
    
    try:
        nominal = float(nominal)
        if nominal <= 0:
            return jsonify({'success': False, 'message': 'Nominal harus lebih dari 0.'}), 400
        
        akun.tambah_saldo(nominal)
        keterangan = f"Top Up dari {metode}"
        akun.catat_transaksi("Top Up", nominal, 0, keterangan)
        
        return jsonify({
            'success': True,
            'message': 'Top Up berhasil!',
            'saldo_baru': akun.saldo,
            'transaksi_id': akun.riwayat_transaksi[-1]['id']
        }), 200
    except (ValueError, TypeError):
        return jsonify({'success': False, 'message': 'Nominal tidak valid.'}), 400

@app.route('/api/transfer', methods=['POST'])
@login_required
def transfer():
    """Endpoint transfer ke bank/ewallet."""
    email = session.get('user_email')
    akun = users_db.get(email)
    
    if not akun:
        return jsonify({'success': False, 'message': 'Akun tidak ditemukan.'}), 404
    
    data = request.get_json()
    tipe_transfer = data.get('tipe', 'bank')  # 'bank' atau 'ewallet'
    nominal = float(data.get('nominal', 0))
    nomor_tujuan = data.get('nomor_tujuan', '')
    tujuan = data.get('tujuan', '')
    
    # Admin fee based on type
    admin_fee = 2500 if tipe_transfer == 'bank' else 1500
    total_biaya = nominal + admin_fee
    
    if akun.saldo < total_biaya:
        return jsonify({
            'success': False,
            'message': f'Saldo tidak mencukupi. Butuh {format_rupiah(total_biaya)}'
        }), 400
    
    berhasil = akun.tarik_saldo(nominal, admin_fee)
    
    if berhasil:
        if tipe_transfer == 'bank':
            keterangan = f"Transfer ke {tujuan} Rek. {nomor_tujuan}"
            jenis = "Transfer"
        else:
            keterangan = f"Transfer ke {tujuan} ({nomor_tujuan})"
            jenis = "Transfer E-Wallet"
        
        akun.catat_transaksi(jenis, nominal, admin_fee, keterangan)
        
        return jsonify({
            'success': True,
            'message': 'Transfer berhasil!',
            'saldo_baru': akun.saldo,
            'transaksi_id': akun.riwayat_transaksi[-1]['id'],
            'total_biaya': total_biaya
        }), 200
    
    return jsonify({'success': False, 'message': 'Transfer gagal.'}), 400

@app.route('/api/pulsa', methods=['POST'])
@login_required
def isi_pulsa():
    """Endpoint isi pulsa."""
    email = session.get('user_email')
    akun = users_db.get(email)
    
    if not akun:
        return jsonify({'success': False, 'message': 'Akun tidak ditemukan.'}), 404
    
    data = request.get_json()
    nominal = float(data.get('nominal', 0))
    provider = data.get('provider', '')
    nomor_hp = data.get('nomor_hp', '')
    
    admin_fee_rate = 0.03 if nominal <= 10000 else 0.015
    admin_fee = nominal * admin_fee_rate
    total_biaya = nominal + admin_fee
    
    if akun.saldo < total_biaya:
        return jsonify({
            'success': False,
            'message': f'Saldo tidak mencukupi. Butuh {format_rupiah(total_biaya)}'
        }), 400
    
    berhasil = akun.tarik_saldo(nominal, admin_fee)
    
    if berhasil:
        keterangan = f"Isi Pulsa {provider} ({nomor_hp})"
        akun.catat_transaksi("Pulsa", nominal, admin_fee, keterangan)
        
        return jsonify({
            'success': True,
            'message': 'Isi pulsa berhasil!',
            'saldo_baru': akun.saldo,
            'transaksi_id': akun.riwayat_transaksi[-1]['id']
        }), 200
    
    return jsonify({'success': False, 'message': 'Isi pulsa gagal.'}), 400

@app.route('/api/kuota', methods=['POST'])
@login_required
def isi_kuota():
    """Endpoint isi kuota data."""
    email = session.get('user_email')
    akun = users_db.get(email)
    
    if not akun:
        return jsonify({'success': False, 'message': 'Akun tidak ditemukan.'}), 404
    
    data = request.get_json()
    nominal = float(data.get('nominal', 0))
    provider = data.get('provider', '')
    nomor_hp = data.get('nomor_hp', '')
    paket = data.get('paket', '')
    
    admin_fee_rate = 0.025 if nominal > 10000 else 0.015
    admin_fee = nominal * admin_fee_rate
    total_biaya = nominal + admin_fee
    
    if akun.saldo < total_biaya:
        return jsonify({
            'success': False,
            'message': f'Saldo tidak mencukupi. Butuh {format_rupiah(total_biaya)}'
        }), 400
    
    berhasil = akun.tarik_saldo(nominal, admin_fee)
    
    if berhasil:
        keterangan = f"Isi Kuota {paket} {provider} ({nomor_hp})"
        akun.catat_transaksi("Kuota", nominal, admin_fee, keterangan)
        
        return jsonify({
            'success': True,
            'message': 'Isi kuota berhasil!',
            'saldo_baru': akun.saldo,
            'transaksi_id': akun.riwayat_transaksi[-1]['id']
        }), 200
    
    return jsonify({'success': False, 'message': 'Isi kuota gagal.'}), 400

@app.route('/api/tarik', methods=['POST'])
@login_required
def tarik_tunai():
    """Endpoint tarik tunai."""
    email = session.get('user_email')
    akun = users_db.get(email)
    
    if not akun:
        return jsonify({'success': False, 'message': 'Akun tidak ditemukan.'}), 404
    
    data = request.get_json()
    nominal = float(data.get('nominal', 0))
    tipe = data.get('tipe', 'ritel')  # 'ritel' atau 'bank'
    tujuan = data.get('tujuan', '')
    nomor = data.get('nomor', '')
    
    admin_fee = 6500 if tipe == 'ritel' else 2500
    total_biaya = nominal + admin_fee
    
    if akun.saldo < total_biaya:
        return jsonify({
            'success': False,
            'message': f'Saldo tidak mencukupi. Butuh {format_rupiah(total_biaya)}'
        }), 400
    
    berhasil = akun.tarik_saldo(nominal, admin_fee)
    
    if berhasil:
        if tipe == 'ritel':
            keterangan = f"Tarik Tunai {nominal} via {tujuan}"
        else:
            keterangan = f"Tarik Tunai ke {tujuan} Rek. {nomor}"
        
        akun.catat_transaksi("Tarik Tunai", nominal, admin_fee, keterangan)
        
        return jsonify({
            'success': True,
            'message': 'Tarik tunai berhasil!',
            'saldo_baru': akun.saldo,
            'transaksi_id': akun.riwayat_transaksi[-1]['id']
        }), 200
    
    return jsonify({'success': False, 'message': 'Tarik tunai gagal.'}), 400

@app.route('/api/history', methods=['GET'])
@login_required
def get_history():
    """Endpoint get riwayat transaksi."""
    email = session.get('user_email')
    akun = users_db.get(email)
    
    if not akun:
        return jsonify({'success': False, 'message': 'Akun tidak ditemukan.'}), 404
    
    return jsonify({
        'success': True,
        'history': list(reversed(akun.riwayat_transaksi))
    }), 200

@app.route('/api/daftar', methods=['GET'])
def get_daftar():
    """Endpoint get daftar bank, provider, dll."""
    return jsonify({
        'banks': DAFTAR_BANK,
        'providers': DAFTAR_PROVIDER,
        'ewallets': DAFTAR_EWALLET,
        'ritelsa': DAFTAR_GERAI_RITEL
    }), 200

if __name__ == '__main__':
    app.run(debug=True, host='localhost', port=5000)
