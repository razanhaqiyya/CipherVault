# 🔐 CipherVault: Secure Local Password Manager

CipherVault adalah aplikasi Desktop Password Manager lokal yang modern dan aman, dibangun menggunakan Python dan CustomTkinter. Proyek ini mendemonstrasikan implementasi kriptografi standar industri untuk melindungi kredensial digital secara *offline*.

![Status: Completed](https://img.shields.io/badge/Status-Completed-success)
![Platform: Windows](https://img.shields.io/badge/Platform-Windows-blue)
![Python: 3.x](https://img.shields.io/badge/Python-3.x-yellow)

## 🌟 Fitur Utama

* **🔐 Autentikasi Super Aman:** Menggunakan algoritma **Argon2id** untuk melakukan *hashing* pada Master Password, standar terkini yang tahan terhadap serangan *brute-force* dan GPU.
* **🛡️ Enkripsi Standar Militer (AEAD):** Menyimpan data kredensial menggunakan **AES-256-GCM**. Kunci enkripsi diturunkan dari Master Password menggunakan Key Derivation Function (KDF) **Scrypt**. Integritas data terjamin (data tidak bisa dimodifikasi di luar aplikasi).
* **💻 Penyimpanan Lokal (Offline):** Menggunakan database SQLite lokal (`vault.db`) yang terisolasi di mesin Anda tanpa koneksi *cloud*, memastikan data Anda tetap berada di tangan Anda.
* **🎲 Generator Sandi Kuat:** Dilengkapi dengan pembuat kata sandi acak CSPRNG (Cryptographically Secure Pseudorandom Number Generator) yang aman.
* **📊 Visual Strength Meter:** Kalkulator kekuatan kata sandi berbasis *Shannon Entropy* secara *real-time*.
* **🎨 UI/UX Modern:** Antarmuka responsif yang mendukung *Dark Mode* dan *Light Mode*, dibangun dengan CustomTkinter.

## 🛠️ Arsitektur Keamanan
1. **Master Password** tidak pernah disimpan dalam bentuk teks biasa (plaintext).
2. **Jalur Autentikasi:** Master Password di-hash menggunakan Argon2id untuk memverifikasi identitas pengguna.
3. **Jalur Enkripsi:** Master Password dilewatkan melalui Scrypt dengan *Salt* acak untuk menghasilkan *Data Encryption Key* (DEK) 32-byte. DEK inilah yang digunakan oleh AES-256-GCM untuk mengenkripsi brankas.
4. **Zero-Knowledge UI:** Password mentah (plaintext) hanya eksis di memori (RAM) sesaat sebelum disalin ke *clipboard*, lalu segera dihapus.

## 🚀 Cara Instalasi & Menjalankan (Panduan Windows)

Ikuti langkah-langkah mudah ini untuk mencoba CipherVault di komputer Anda:

### Prasyarat:
* Pastikan Anda telah menginstal **Python 3.8 atau lebih baru**.
* Git (opsional, untuk *cloning*).

### Langkah 1: Unduh Proyek
Buka terminal (CMD/PowerShell) dan jalankan perintah indentasi di bawah ini:

    git clone [https://github.com/razanhaqiyya/CipherVault.git](https://github.com/razanhaqiyya/CipherVault.git)
    cd CipherVault

*(Atau Anda bisa mengunduh file ZIP secara langsung dari halaman GitHub ini dan mengekstraknya).*

### Langkah 2: Instalasi Otomatis
Kami telah menyediakan skrip *batch* untuk mempermudah pengaturan *Virtual Environment* dan instalasi *library* pendukung.
* Klik ganda pada file **setup.bat**.
* Tunggu hingga proses instalasi selesai (terminal akan menutup sendiri atau meminta Anda menekan tombol).

### Langkah 3: Buka Aplikasi
Setelah instalasi selesai, Anda tidak perlu menggunakan terminal lagi.
* Klik ganda pada file **Start_CipherVault.bat** setiap kali Anda ingin membuka aplikasi.

## 📦 Tech Stack
* **Language:** Python
* **GUI Framework:** CustomTkinter
* **Cryptography:** `cryptography` (AES-GCM, Scrypt), `argon2-cffi`
* **Database:** SQLite3

## ⚠️ Disclaimer
Proyek ini dibangun untuk tujuan edukasi. Meskipun menggunakan algoritma standar industri, sangat disarankan untuk melakukan audit keamanan mandiri sebelum menggunakannya untuk menyimpan data yang sangat sensitif.

---
*Dibuat oleh Razan - Computer Engineering Student*
