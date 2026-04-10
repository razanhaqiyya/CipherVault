import os
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# Inisialisasi Argon2id (Standard parameters)
ph = PasswordHasher()

def hash_master_password(password: str) -> str:
    """Menghasilkan hash Argon2id dari Master Password."""
    return ph.hash(password)

def verify_master_password(stored_hash: str, password: str) -> bool:
    """Memverifikasi Master Password yang dimasukkan dengan hash di DB."""
    try:
        return ph.verify(stored_hash, password)
    except VerifyMismatchError:
        return False

def derive_encryption_key(password: str, salt: bytes) -> bytes:
    """Menurunkan kunci AES 32-byte dari Master Password menggunakan Scrypt."""
    kdf = Scrypt(
        salt=salt,
        length=32,
        n=2**14,
        r=8,
        p=1,
    )
    return kdf.derive(password.encode('utf-8'))

def encrypt_data(key: bytes, plaintext: str) -> tuple[bytes, bytes]:
    """Mengenripsi string data menggunakan AES-256-GCM. Mengembalikan (nonce, ciphertext)."""
    aesgcm = AESGCM(key)
    nonce = os.urandom(12) # GCM merekomendasikan nonce 12 byte
    # Library cryptography otomatis menempelkan Auth Tag di akhir ciphertext
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode('utf-8'), None)
    return nonce, ciphertext

def decrypt_data(key: bytes, nonce: bytes, ciphertext: bytes) -> str:
    """Mendekripsi ciphertext AES-256-GCM. Akan raise exception jika data dimodifikasi."""
    aesgcm = AESGCM(key)
    plaintext_bytes = aesgcm.decrypt(nonce, ciphertext, None)
    return plaintext_bytes.decode('utf-8')