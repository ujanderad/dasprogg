/* ========================================
   DANA-LITE - JavaScript Functionality
   ======================================== */

// Global variables
let currentUser = null;
let daftarData = {
    banks: [],
    providers: [],
    ewallets: [],
    ritelsa: []
};

// ========== PAGE SWITCHING ==========

function switchPage(pageName) {
    // Hide all pages
    const pages = document.querySelectorAll('.page');
    pages.forEach(page => page.classList.remove('active'));

    // Show selected page
    const selectedPage = document.getElementById('page-' + pageName);
    if (selectedPage) {
        selectedPage.classList.add('active');
    }

    // Update nav items
    const navItems = document.querySelectorAll('.nav-item');
    navItems.forEach(item => item.classList.remove('active'));
    
    // Find and activate the clicked nav item
    if (event && event.target) {
        event.target.classList.add('active');
    }

    // Load data for specific pages
    if (pageName === 'history') {
        loadHistory();
    } else if (pageName === 'profile') {
        loadProfile();
    } else if (pageName === 'home') {
        loadHome();
    }
}

// ========== LOGOUT ==========

async function handleLogout() {
    try {
        await fetch('/api/logout', { method: 'POST' });
        window.location.href = '/';
    } catch (error) {
        console.error('Logout error:', error);
    }
}

// ========== HOME PAGE ==========

async function loadHome() {
    try {
        const response = await fetch('/api/profile');
        const data = await response.json();
        
        if (data.success) {
            currentUser = data.profile;
            const displaySaldoElement = document.getElementById('displaySaldo');
            if (displaySaldoElement) {
                displaySaldoElement.textContent = formatRupiah(currentUser.saldo);
            }
            document.getElementById('greeting').textContent = 
                `Selamat datang, ${currentUser.nama_lengkap || 'Pengguna DANA-LITE'}!`;
            
            updateClock();
            loadRecentTransactions();
        }
    } catch (error) {
        console.error('Error loading home:', error);
    }
}

function updateClock() {
    setInterval(() => {
        const now = new Date();
        const options = { 
            weekday: 'long', 
            year: 'numeric', 
            month: 'long', 
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit',
            second: '2-digit'
        };
        const timeString = now.toLocaleDateString('id-ID', options);
        const element = document.getElementById('currentTime');
        if (element) {
            element.textContent = timeString;
        }
    }, 1000);
}

async function loadRecentTransactions() {
    try {
        const response = await fetch('/api/history');
        const data = await response.json();
        
        if (data.success) {
            const container = document.getElementById('recentTransactions');
            const recent = data.history.slice(0, 5);
            
            if (recent.length === 0) {
                container.innerHTML = '<p style="text-align: center; color: #94a3b8;">Belum ada transaksi</p>';
                return;
            }

            container.innerHTML = recent.map(trx => `
                <div class="transaction-item">
                    <div class="transaction-info">
                        <div class="transaction-title">${trx.jenis}</div>
                        <div class="transaction-time">${trx.waktu}</div>
                        <div class="transaction-status ${trx.status === 'SUKSES' ? '' : 'failed'}">
                            ${trx.status}
                        </div>
                    </div>
                    <div class="transaction-amount ${trx.jenis === 'Top Up' ? 'in' : 'out'}">
                        ${trx.jenis === 'Top Up' ? '+' : '-'}${formatRupiah(trx.nominal)}
                    </div>
                </div>
            `).join('');
        }
    } catch (error) {
        console.error('Error loading transactions:', error);
    }
}

// ========== PROFILE PAGE ==========

async function loadProfile() {
    try {
        const response = await fetch('/api/profile');
        const data = await response.json();
        
        if (data.success) {
            currentUser = data.profile;
            displayProfileInfo(data.profile);
        }
    } catch (error) {
        console.error('Error loading profile:', error);
    }
}

function displayProfileInfo(profile) {
    const html = `
        <p>
            <span>Email:</span>
            <span>${profile.email}</span>
        </p>
        <p>
            <span>Nama Lengkap:</span>
            <span>${profile.nama_lengkap || 'Belum diisi'}</span>
        </p>
        <p>
            <span>Tanggal Lahir:</span>
            <span>${profile.tanggal_lahir || 'Belum diisi'}</span>
        </p>
        <p>
            <span>Umur:</span>
            <span>${profile.umur || 'Belum diisi'} tahun</span>
        </p>
        <p>
            <span>Nomor HP:</span>
            <span>${profile.nomor_hp || 'Belum diisi'}</span>
        </p>
        <p>
            <span>Saldo:</span>
            <span>${formatRupiah(profile.saldo)}</span>
        </p>
    `;
    document.getElementById('profileDisplay').innerHTML = html;
}

function toggleProfileEdit() {
    const editForm = document.getElementById('profileEditForm');
    editForm.style.display = editForm.style.display === 'none' ? 'block' : 'none';
    
    if (editForm.style.display === 'block' && currentUser) {
        document.getElementById('editNamaLengkap').value = currentUser.nama_lengkap || '';
        document.getElementById('editTanggalLahir').value = currentUser.tanggal_lahir || '';
        document.getElementById('editNomorHP').value = currentUser.nomor_hp || '';
    }
}

async function handleProfileUpdate(event) {
    event.preventDefault();
    
    const profileData = {
        nama_lengkap: document.getElementById('editNamaLengkap').value,
        tanggal_lahir: document.getElementById('editTanggalLahir').value,
        nomor_hp: document.getElementById('editNomorHP').value
    };

    const messageDiv = document.getElementById('profileMessage');

    try {
        const response = await fetch('/api/profile', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(profileData)
        });

        const data = await response.json();
        
        if (data.success) {
            messageDiv.className = 'message success';
            messageDiv.textContent = '✅ ' + data.message;
            currentUser = data.profile;
            displayProfileInfo(data.profile);
            toggleProfileEdit();
        } else {
            messageDiv.className = 'message error';
            messageDiv.textContent = '❌ ' + data.message;
        }
    } catch (error) {
        messageDiv.className = 'message error';
        messageDiv.textContent = '❌ Terjadi kesalahan: ' + error.message;
    }
}

// ========== HISTORY PAGE ==========

async function loadHistory() {
    try {
        const response = await fetch('/api/history');
        const data = await response.json();
        
        if (data.success && data.history.length > 0) {
            const container = document.getElementById('historyContainer');
            container.innerHTML = data.history.map(trx => `
                <div class="section-card">
                    <div style="display: flex; justify-content: space-between; align-items: start;">
                        <div>
                            <h4 style="color: #0ea5e9; margin-bottom: 0.5rem;">${trx.jenis}</h4>
                            <p style="font-size: 0.875rem; color: #cbd5e1; margin-bottom: 0.25rem;">
                                <strong>ID:</strong> ${trx.id}
                            </p>
                            <p style="font-size: 0.875rem; color: #cbd5e1; margin-bottom: 0.25rem;">
                                <strong>Waktu:</strong> ${trx.waktu}
                            </p>
                            <p style="font-size: 0.875rem; color: #cbd5e1; margin-bottom: 0.25rem;">
                                <strong>Keterangan:</strong> ${trx.keterangan}
                            </p>
                            <span class="transaction-status ${trx.status === 'SUKSES' ? '' : 'failed'}" style="font-size: 0.75rem;">
                                ${trx.status}
                            </span>
                        </div>
                        <div style="text-align: right;">
                            <p style="font-weight: 700; font-size: 1.125rem; color: ${trx.jenis === 'Top Up' ? '#10b981' : '#ef4444'}; margin-bottom: 0.5rem;">
                                ${trx.jenis === 'Top Up' ? '+' : '-'}${formatRupiah(trx.nominal)}
                            </p>
                            ${trx.admin_fee > 0 ? `
                                <p style="font-size: 0.875rem; color: #cbd5e1;">
                                    <strong>Admin:</strong> ${formatRupiah(trx.admin_fee)}
                                </p>
                                <p style="font-size: 0.875rem; color: #cbd5e1;">
                                    <strong>Total:</strong> ${formatRupiah(trx.nominal + trx.admin_fee)}
                                </p>
                            ` : ''}
                        </div>
                    </div>
                </div>
            `).join('');
        } else {
            document.getElementById('historyContainer').innerHTML = 
                '<p style="text-align: center; color: #cbd5e1; padding: 2rem;">Belum ada riwayat transaksi</p>';
        }
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

// ========== TOP UP ==========

document.addEventListener('DOMContentLoaded', () => {
    // Top up metode handler
    const topupMetode = document.getElementById('topupMetode');
    if (topupMetode) {
        topupMetode.addEventListener('change', (e) => {
            const bankInfo = document.getElementById('bankInfo');
            bankInfo.style.display = e.target.value === 'Bank' ? 'block' : 'none';
        });
    }
});

async function handleTopup(event) {
    event.preventDefault();
    
    const nominal = parseFloat(document.getElementById('topupNominal').value);
    const metode = document.getElementById('topupMetode').value;
    const messageDiv = document.getElementById('topupMessage');

    if (nominal <= 0) {
        messageDiv.className = 'message error';
        messageDiv.textContent = '❌ Nominal harus lebih dari 0';
        return;
    }

    try {
        const response = await fetch('/api/topup', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ nominal, metode })
        });

        const data = await response.json();
        
        if (data.success) {
            messageDiv.className = 'message success';
            messageDiv.textContent = `✅ ${data.message} 💰 Saldo baru: ${formatRupiah(data.saldo_baru)}`;
            document.getElementById('topupNominal').value = '';
            currentUser.saldo = data.saldo_baru;
            const displaySaldoElement = document.getElementById('displaySaldo');
            if (displaySaldoElement) {
                displaySaldoElement.textContent = formatRupiah(data.saldo_baru);
            }
            setTimeout(() => { loadHome(); loadRecentTransactions(); }, 1500);
        } else {
            messageDiv.className = 'message error';
            messageDiv.textContent = '❌ ' + data.message;
        }
    } catch (error) {
        messageDiv.className = 'message error';
        messageDiv.textContent = '❌ Terjadi kesalahan: ' + error.message;
    }
}

function updateTopupUI() {
    const metode = document.getElementById('topupMetode').value;
    const bankInfo = document.getElementById('bankInfo');
    const ewalletInfo = document.getElementById('ewalletInfo');
    
    if (metode === 'Bank') {
        bankInfo.style.display = 'block';
        ewalletInfo.style.display = 'none';
    } else if (metode === 'E-Wallet') {
        bankInfo.style.display = 'none';
        ewalletInfo.style.display = 'block';
    } else {
        bankInfo.style.display = 'none';
        ewalletInfo.style.display = 'none';
    }
}

// ========== TRANSFER ==========

async function loadTransferData() {
    try {
        const response = await fetch('/api/daftar');
        const data = await response.json();
        daftarData = data;
        
        console.log('Daftar data loaded:', daftarData);

        // Load banks
        const bankSelect = document.getElementById('bankTujuan');
        if (bankSelect && data.banks && data.banks.length > 0) {
            const bankOptions = '<option value="">Pilih Bank</option>' + 
                data.banks.map((b, i) => `<option value="${i}">${b}</option>`).join('');
            bankSelect.innerHTML = bankOptions;
            console.log('Banks loaded:', data.banks);
        }

        const bankTarikSelect = document.getElementById('bankTarikTujuan');
        if (bankTarikSelect && data.banks && data.banks.length > 0) {
            bankTarikSelect.innerHTML = '<option value="">Pilih Bank</option>' + 
                data.banks.map((b, i) => `<option value="${i}">${b}</option>`).join('');
        }

        // Load ewallets
        const ewalletSelect = document.getElementById('ewalletTujuan');
        if (ewalletSelect) {
            const ewalletOptions = data.ewallets && data.ewallets.length > 0
                ? '<option value="">Pilih E-Wallet</option>' + 
                  data.ewallets.map((e, i) => `<option value="${i}">${e}</option>`).join('')
                : '<option value="">Tidak ada E-Wallet</option>';
            ewalletSelect.innerHTML = ewalletOptions;
            console.log('E-wallets loaded:', data.ewallets);
        }

        // Load providers
        const pulseProvider = document.getElementById('pulseProvider');
        if (pulseProvider && data.providers && data.providers.length > 0) {
            pulseProvider.innerHTML = '<option value="">Pilih Provider</option>' + 
                data.providers.map((p, i) => `<option value="${i}">${p}</option>`).join('');
            console.log('Providers loaded:', data.providers);
        }

        const kuotaProvider = document.getElementById('kuotaProvider');
        if (kuotaProvider && data.providers && data.providers.length > 0) {
            kuotaProvider.innerHTML = '<option value="">Pilih Provider</option>' + 
                data.providers.map((p, i) => `<option value="${i}">${p}</option>`).join('');
        }

        // Load gerai ritel
        const ritelGerai = document.getElementById('ritelGerai');
        if (ritelGerai && data.ritelsa && data.ritelsa.length > 0) {
            ritelGerai.innerHTML = '<option value="">Pilih Gerai</option>' + 
                data.ritelsa.map((r, i) => `<option value="${i}">${r}</option>`).join('');
            console.log('Gerai ritel loaded:', data.ritelsa);
        }
    } catch (error) {
        console.error('Error loading daftar data:', error);
    }
}

function updateTransferUI() {
    const tipe = document.getElementById('transferTipe').value;
    console.log('updateTransferUI called with tipe:', tipe);
    console.log('Current daftarData:', daftarData);
    
    const bankDiv = document.getElementById('bankSelect');
    const ewalletDiv = document.getElementById('ewalletSelect');
    
    bankDiv.style.display = tipe === 'bank' ? 'block' : 'none';
    ewalletDiv.style.display = tipe === 'ewallet' ? 'block' : 'none';
    
    console.log('Bank div display:', bankDiv.style.display);
    console.log('Ewallet div display:', ewalletDiv.style.display);
}

async function handleTransfer(event) {
    event.preventDefault();
    
    const tipe = document.getElementById('transferTipe').value;
    const messageDiv = document.getElementById('transferMessage');
    
    if (!tipe) {
        messageDiv.className = 'message error';
        messageDiv.textContent = '❌ Pilih tipe transfer terlebih dahulu';
        return;
    }
    
    let tujuan, nomor_tujuan;
    let idx = '';

    if (tipe === 'bank') {
        idx = document.getElementById('bankTujuan').value;
        if (!idx) {
            messageDiv.className = 'message error';
            messageDiv.textContent = '❌ Pilih bank tujuan';
            return;
        }
        tujuan = daftarData.banks[parseInt(idx)];
        nomor_tujuan = document.getElementById('transferNomor').value;
    } else if (tipe === 'ewallet') {
        idx = document.getElementById('ewalletTujuan').value;
        if (!idx) {
            messageDiv.className = 'message error';
            messageDiv.textContent = '❌ Pilih e-wallet tujuan';
            return;
        }
        tujuan = daftarData.ewallets[parseInt(idx)];
        nomor_tujuan = document.getElementById('transferNomor').value;
    }
    
    if (!nomor_tujuan) {
        messageDiv.className = 'message error';
        messageDiv.textContent = '❌ Masukkan nomor tujuan';
        return;
    }

    const nominal = parseFloat(document.getElementById('transferNominal').value);
    
    if (isNaN(nominal) || nominal <= 0) {
        messageDiv.className = 'message error';
        messageDiv.textContent = '❌ Nominal harus lebih dari 0';
        return;
    }

    try {
        const transferData = { 
            tipe, 
            nominal, 
            tujuan, 
            nomor_tujuan 
        };
        
        console.log('Sending transfer data:', transferData);
        
        const response = await fetch('/api/transfer', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(transferData)
        });

        const data = await response.json();
        console.log('Transfer response:', data);
        
        if (data.success) {
            messageDiv.className = 'message success';
            messageDiv.textContent = `✅ ${data.message} 💵 Saldo baru: ${formatRupiah(data.saldo_baru)}`;
            currentUser.saldo = data.saldo_baru;
            const displaySaldoElement = document.getElementById('displaySaldo');
            if (displaySaldoElement) {
                displaySaldoElement.textContent = formatRupiah(data.saldo_baru);
            }
            setTimeout(() => {
                document.querySelector('#page-transfer form').reset();
                loadHome();
                loadRecentTransactions();
            }, 1500);
        } else {
            messageDiv.className = 'message error';
            messageDiv.textContent = '❌ ' + data.message;
        }
    } catch (error) {
        messageDiv.className = 'message error';
        messageDiv.textContent = '❌ Terjadi kesalahan: ' + error.message;
        console.error('Transfer error:', error);
    }
}

// ========== PULSA ==========

async function handlePulsa(event) {
    event.preventDefault();
    
    const providerIdx = document.getElementById('pulseProvider').value;
    const provider = daftarData.providers[providerIdx];
    const nomor_hp = document.getElementById('pulsePhone').value;
    const nominal = parseFloat(document.getElementById('pulseNominal').value);
    const messageDiv = document.getElementById('pulseMessage');

    if (!nominal) {
        messageDiv.className = 'message error';
        messageDiv.textContent = '❌ Pilih nominal pulsa terlebih dahulu';
        return;
    }

    try {
        const response = await fetch('/api/pulsa', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ nominal, provider, nomor_hp })
        });

        const data = await response.json();
        
        if (data.success) {
            messageDiv.className = 'message success';
            messageDiv.textContent = `✅ ${data.message} 💵 Saldo baru: ${formatRupiah(data.saldo_baru)}`;
            currentUser.saldo = data.saldo_baru;
            const displaySaldoElement = document.getElementById('displaySaldo');
            if (displaySaldoElement) {
                displaySaldoElement.textContent = formatRupiah(data.saldo_baru);
            }
            setTimeout(() => {
                document.querySelector('#page-pulsa form').reset();
                loadHome();
                loadRecentTransactions();
            }, 1500);
        } else {
            messageDiv.className = 'message error';
            messageDiv.textContent = '❌ ' + data.message;
        }
    } catch (error) {
        messageDiv.className = 'message error';
        messageDiv.textContent = '❌ Terjadi kesalahan: ' + error.message;
    }
}

// ========== KUOTA ==========

function updateKuotaNominal() {
    const paket = document.getElementById('kuotaPaket').value;
    const nominal = paket.split('-')[0];
    document.getElementById('kuotaNominal').value = nominal;
}

async function handleKuota(event) {
    event.preventDefault();
    
    const providerIdx = document.getElementById('kuotaProvider').value;
    const provider = daftarData.providers[providerIdx];
    const nomor_hp = document.getElementById('kuotaPhone').value;
    const paket = document.getElementById('kuotaPaket').value;
    const nominal = parseFloat(paket.split('-')[0]);
    const messageDiv = document.getElementById('kuotaMessage');

    try {
        const response = await fetch('/api/kuota', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ nominal, provider, nomor_hp, paket })
        });

        const data = await response.json();
        
        if (data.success) {
            messageDiv.className = 'message success';
            messageDiv.textContent = `✅ ${data.message} 💵 Saldo baru: ${formatRupiah(data.saldo_baru)}`;
            currentUser.saldo = data.saldo_baru;
            const displaySaldoElement = document.getElementById('displaySaldo');
            if (displaySaldoElement) {
                displaySaldoElement.textContent = formatRupiah(data.saldo_baru);
            }
            setTimeout(() => {
                document.querySelector('#page-kuota form').reset();
                loadHome();
                loadRecentTransactions();
            }, 1500);
        } else {
            messageDiv.className = 'message error';
            messageDiv.textContent = '❌ ' + data.message;
        }
    } catch (error) {
        messageDiv.className = 'message error';
        messageDiv.textContent = '❌ Terjadi kesalahan: ' + error.message;
    }
}

// ========== TARIK TUNAI ==========

function updateTarikUI() {
    const tipe = document.getElementById('tarikTipe').value;
    document.getElementById('ritelSelect').style.display = tipe === 'ritel' ? 'block' : 'none';
    document.getElementById('bankTarikSelect').style.display = tipe === 'bank' ? 'block' : 'none';
}

async function handleTarik(event) {
    event.preventDefault();
    
    const tipe = document.getElementById('tarikTipe').value;
    const messageDiv = document.getElementById('tarikMessage');
    
    if (!tipe) {
        messageDiv.className = 'message error';
        messageDiv.textContent = '❌ Pilih tipe tarik tunai terlebih dahulu';
        return;
    }
    
    let tujuan, nomor;
    let idx = '';

    if (tipe === 'ritel') {
        idx = document.getElementById('ritelGerai').value;
        if (!idx) {
            messageDiv.className = 'message error';
            messageDiv.textContent = '❌ Pilih gerai ritel';
            return;
        }
        tujuan = daftarData.ritelsa[parseInt(idx)];
        nomor = '';
    } else if (tipe === 'bank') {
        idx = document.getElementById('bankTarikTujuan').value;
        if (!idx) {
            messageDiv.className = 'message error';
            messageDiv.textContent = '❌ Pilih bank tujuan';
            return;
        }
        tujuan = daftarData.banks[parseInt(idx)];
        nomor = document.getElementById('tarikRekening').value;
        
        if (!nomor) {
            messageDiv.className = 'message error';
            messageDiv.textContent = '❌ Masukkan nomor rekening';
            return;
        }
    }

    const nominal = parseFloat(document.getElementById('tarikNominal').value);
    
    if (isNaN(nominal) || nominal < 50000) {
        messageDiv.className = 'message error';
        messageDiv.textContent = '❌ Nominal tarik minimal Rp 50.000';
        return;
    }
    
    if (nominal % 10000 !== 0) {
        messageDiv.className = 'message error';
        messageDiv.textContent = '❌ Nominal harus kelipatan Rp 10.000';
        return;
    }

    try {
        const tarikData = { nominal, tipe, tujuan, nomor };
        console.log('Sending tarik tunai data:', tarikData);
        
        const response = await fetch('/api/tarik', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(tarikData)
        });

        const data = await response.json();
        console.log('Tarik tunai response:', data);
        
        if (data.success) {
            messageDiv.className = 'message success';
            messageDiv.textContent = `✅ ${data.message} 💵 Saldo baru: ${formatRupiah(data.saldo_baru)}`;
            currentUser.saldo = data.saldo_baru;
            const displaySaldoElement = document.getElementById('displaySaldo');
            if (displaySaldoElement) {
                displaySaldoElement.textContent = formatRupiah(data.saldo_baru);
            }
            setTimeout(() => {
                document.querySelector('#page-tarik form').reset();
                loadHome();
                loadRecentTransactions();
            }, 1500);
        } else {
            messageDiv.className = 'message error';
            messageDiv.textContent = '❌ ' + data.message;
        }
    } catch (error) {
        messageDiv.className = 'message error';
        messageDiv.textContent = '❌ Terjadi kesalahan: ' + error.message;
        console.error('Tarik tunai error:', error);
    }
}

// ========== UTILITY FUNCTIONS ==========

function formatRupiah(amount) {
    if (!amount) return 'Rp 0';
    const str = Math.floor(amount).toString();
    let result = '';
    for (let i = str.length - 1, count = 0; i >= 0; i--, count++) {
        if (count > 0 && count % 3 === 0) result = '.' + result;
        result = str[i] + result;
    }
    return 'Rp ' + result;
}

// ========== PULSA BUTTONS HANDLER ==========

document.addEventListener('DOMContentLoaded', () => {
    loadTransferData();
    loadHome();

    // Pulsa buttons
    const pulsaButtons = document.querySelectorAll('.pulsa-btn');
    pulsaButtons.forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            pulsaButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            document.getElementById('pulseNominal').value = btn.dataset.value;
        });
    });

    // Update user email in navbar
    const emailSpan = document.getElementById('userEmail');
    if (emailSpan) {
        fetch('/api/profile')
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    emailSpan.textContent = data.profile.email;
                }
            })
            .catch(err => console.error('Error:', err));
    }
});
