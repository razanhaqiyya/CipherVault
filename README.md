# 🔐 CipherVault: Secure Local Password Manager

CipherVault is a modern, secure, and offline desktop password manager built with Python and CustomTkinter. This project demonstrates the implementation of industry-standard cryptography to protect your digital credentials locally.

![Status: Completed](https://img.shields.io/badge/Status-Completed-success)
![Platform: Windows](https://img.shields.io/badge/Platform-Windows-blue)
![Python: 3.x](https://img.shields.io/badge/Python-3.x-yellow)

## 🌟 Key Features

* **🔐 Ultra-Secure Authentication:** Utilizes **Argon2id** for Master Password hashing—the current industry standard that is highly resistant to brute-force and GPU-based attacks.
* **🛡️ Military-Grade Encryption (AEAD):** Secures your credentials using **AES-256-GCM**. The Data Encryption Key (DEK) is securely derived from your Master Password using the **Scrypt** Key Derivation Function (KDF). This ensures both confidentiality and data integrity (tamper-proof).
* **💻 Offline-First Storage:** Leverages a local SQLite database (`vault.db`) fully isolated on your machine without any cloud connectivity, ensuring your data remains entirely in your hands.
* **🎲 Robust Password Generator:** Features a built-in Cryptographically Secure Pseudorandom Number Generator (CSPRNG) for creating strong, random passwords on the fly.
* **📊 Visual Strength Meter:** Real-time password strength calculation based on *Shannon Entropy*.
* **🎨 Modern UI/UX:** A fully responsive and sleek interface with Dark/Light mode support, powered by CustomTkinter.

## 🛠️ Security Architecture

1. **Zero Plaintext Storage:** The Master Password is never saved to the disk in plain text.
2. **Authentication Flow:** The input password is hashed using Argon2id to securely verify user identity.
3. **Encryption Flow:** The Master Password is passed through Scrypt alongside a randomized cryptographic salt to derive a 32-byte Data Encryption Key (DEK). This DEK is then used by the AES-256-GCM cipher to encrypt and decrypt the vault.
4. **Zero-Knowledge UI:** Decrypted passwords only exist temporarily in volatile memory (RAM) right before being copied to the clipboard, after which the variables are promptly cleared.

## 🚀 Installation & Usage (Windows Guide)

Follow these steps to run CipherVault on your local machine:

### Prerequisites:
* **Python 3.8 or higher** installed on your system.
* Git (optional, for cloning).

### Step 1: Download the Project
Open your terminal (CMD/PowerShell) and run the following commands:

    git clone https://github.com/razanhaqiyya/CipherVault.git
    cd CipherVault

*(Alternatively, you can download the ZIP file directly from this repository and extract it).*

### Step 2: Automated Installation
We provide an automated batch script to set up the Virtual Environment and install all required dependencies seamlessly.
* Double-click the **`setup.bat`** file.
* Wait for the installation to finish (the terminal will close automatically or prompt you to press any key).

### Step 3: Launch the Application
Once installed, you no longer need to use the terminal.
* Simply double-click the **`Start_CipherVault.bat`** file whenever you want to open the application. 

## 📦 Tech Stack

* **Language:** Python
* **GUI Framework:** CustomTkinter
* **Cryptography:** `cryptography` (AES-GCM, Scrypt), `argon2-cffi`
* **Database:** SQLite3

## ⚠️ Disclaimer
This project was built for educational purposes. While it implements industry-standard cryptographic algorithms, independent security auditing is highly recommended before using it to store critically sensitive data.

---
*Built by Razan - Computer Engineering Student*
