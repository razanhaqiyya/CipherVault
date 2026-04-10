import sqlite3
import os
import sys

# Logika cerdas untuk mendeteksi apakah aplikasi berjalan sebagai .exe atau script Python biasa
if getattr(sys, 'frozen', False):
    # Jika berjalan sebagai .exe, simpan folder data sejajar dengan file .exe
    BASE_DIR = os.path.dirname(sys.executable)
else:
    # Jika dijalankan dari IDE/Terminal biasa
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))

DB_DIR = os.path.join(BASE_DIR, 'data')
os.makedirs(DB_DIR, exist_ok=True)
DB_PATH = os.path.join(DB_DIR, 'vault.db')

def get_connection():
    """Membuat dan mengembalikan koneksi SQLite."""
    return sqlite3.connect(DB_PATH)

def init_db():
    """Membuat tabel jika belum ada saat aplikasi pertama kali dijalankan."""
    with get_connection() as conn:
        cursor = conn.cursor()
        
        # Tabel Konfigurasi Vault (hanya 1 baris)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vault_config (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                master_hash TEXT NOT NULL,
                kdf_salt BLOB NOT NULL
            )
        ''')
        
        # Tabel Kredensial Password
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS credentials (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                website TEXT NOT NULL,
                username TEXT NOT NULL,
                encrypted_password BLOB NOT NULL,
                nonce BLOB NOT NULL,
                tag TEXT
            )
        ''')
        conn.commit()

def is_vault_setup() -> bool:
    """Mengecek apakah vault sudah pernah di-setup (apakah ada master password)."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM vault_config")
        count = cursor.fetchone()[0]
        return count > 0

def setup_vault(master_hash: str, kdf_salt: bytes):
    """Menyimpan hash Master Password dan Salt KDF untuk pertama kalinya."""
    with get_connection() as conn:
        cursor = conn.cursor()
        # Menggunakan INSERT OR REPLACE memastikan kita tidak melanggar CHECK (id=1)
        cursor.execute('''
            INSERT OR REPLACE INTO vault_config (id, master_hash, kdf_salt)
            VALUES (1, ?, ?)
        ''', (master_hash, kdf_salt))
        conn.commit()

def get_vault_config() -> tuple:
    """Mengambil Master Hash dan KDF Salt. Mengembalikan (master_hash, kdf_salt)."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT master_hash, kdf_salt FROM vault_config WHERE id = 1")
        return cursor.fetchone()

def add_credential(website: str, username: str, encrypted_password: bytes, nonce: bytes, tag: str = ""):
    """Menyimpan kredensial baru yang sudah dienkripsi ke dalam database."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO credentials (website, username, encrypted_password, nonce, tag)
            VALUES (?, ?, ?, ?, ?)
        ''', (website, username, encrypted_password, nonce, tag))
        conn.commit()

def get_all_credentials() -> list:
    """Mengambil semua kredensial dari database."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, website, username, encrypted_password, nonce, tag FROM credentials")
        return cursor.fetchall()