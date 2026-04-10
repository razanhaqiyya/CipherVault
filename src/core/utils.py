import secrets
import string
import math

def generate_secure_password(length: int = 16, use_upper: bool = True, 
                             use_digits: bool = True, use_symbols: bool = True) -> str:
    """Menghasilkan password acak yang aman secara kriptografi."""
    characters = string.ascii_lowercase
    if use_upper:
        characters += string.ascii_uppercase
    if use_digits:
        characters += string.digits
    if use_symbols:
        characters += string.punctuation

    # Memastikan setidaknya ada 1 karakter dari setiap grup yang dipilih
    password = []
    if use_upper: password.append(secrets.choice(string.ascii_uppercase))
    if use_digits: password.append(secrets.choice(string.digits))
    if use_symbols: password.append(secrets.choice(string.punctuation))
    
    # Sisa panjang password diisi acak dari seluruh pool karakter
    while len(password) < length:
        password.append(secrets.choice(characters))

    # Acak ulang urutannya agar pola awal (huruf besar, angka, simbol) tidak mudah ditebak
    secrets.SystemRandom().shuffle(password)
    return ''.join(password)

def calculate_entropy(password: str) -> float:
    """
    Menghitung Shannon Entropy dari sebuah password.
    Rumus: Entropy = Length * log2(Pool Size)
    """
    if not password:
        return 0.0

    pool_size = 0
    if any(c.islower() for c in password): pool_size += 26
    if any(c.isupper() for c in password): pool_size += 26
    if any(c.isdigit() for c in password): pool_size += 10
    if any(c in string.punctuation for c in password): pool_size += len(string.punctuation)

    if pool_size == 0:
        return 0.0

    # L * log2(R)
    entropy = len(password) * math.log2(pool_size)
    return entropy