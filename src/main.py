import os
import customtkinter as ctk
from core import crypto_logic, utils
from database import db_manager
from tkinter import messagebox

# Setup tema dasar
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class CipherVaultApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("CipherVault")
        self.geometry("500x400")
        self.resizable(False, False)
        
        # Inisialisasi Database
        db_manager.init_db()
        
        # Variabel Sesi (Sangat Penting!)
        # Key ini HANYA hidup di RAM selama aplikasi terbuka dan sudah di-unlock
        self.session_key: bytes | None = None
        
        self.current_frame = None
        self.check_initial_state()

    def switch_frame(self, frame_class):
        """Menghapus layar saat ini dan menggantinya dengan layar baru."""
        if self.current_frame is not None:
            self.current_frame.destroy()
        self.current_frame = frame_class(self)
        self.current_frame.pack(fill="both", expand=True)

    def check_initial_state(self):
        """Menentukan layar pertama berdasarkan status database."""
        if db_manager.is_vault_setup():
            self.switch_frame(LoginFrame)
        else:
            self.switch_frame(SetupFrame)

class SetupFrame(ctk.CTkFrame):
    def __init__(self, master: CipherVaultApp):
        super().__init__(master)
        self.master = master
        
        ctk.CTkLabel(self, text="Welcome to CipherVault", font=("Arial", 24, "bold")).pack(pady=(40, 10))
        ctk.CTkLabel(self, text="Create your Master Password.\nMake it strong and memorable!").pack(pady=(0, 30))
        
        self.pwd_entry = ctk.CTkEntry(self, placeholder_text="Master Password", show="*", width=250)
        self.pwd_entry.pack(pady=10)
        
        self.confirm_entry = ctk.CTkEntry(self, placeholder_text="Confirm Master Password", show="*", width=250)
        self.confirm_entry.pack(pady=10)
        
        self.error_label = ctk.CTkLabel(self, text="", text_color="red")
        self.error_label.pack()
        
        ctk.CTkButton(self, text="Initialize Vault", command=self.setup_vault).pack(pady=20)

    def setup_vault(self):
        pwd = self.pwd_entry.get()
        confirm = self.confirm_entry.get()
        
        if len(pwd) < 8:
            self.error_label.configure(text="Password must be at least 8 characters!")
            return
        if pwd != confirm:
            self.error_label.configure(text="Passwords do not match!")
            return
            
        # 1. Buat Salt acak untuk KDF
        salt = os.urandom(16)
        # 2. Hash Master Password menggunakan Argon2
        master_hash = crypto_logic.hash_master_password(pwd)
        
        # 3. Simpan ke Database
        db_manager.setup_vault(master_hash, salt)
        
        # 4. Derive key untuk sesi saat ini dan masuk ke Dashboard
        self.master.session_key = crypto_logic.derive_encryption_key(pwd, salt)
        
        # Hapus sisa string dari memori (best effort di Python)
        del pwd, confirm 
        
        self.master.switch_frame(DashboardFrame) # Nanti kita buat class ini

class LoginFrame(ctk.CTkFrame):
    def __init__(self, master: CipherVaultApp):
        super().__init__(master)
        self.master = master
        
        ctk.CTkLabel(self, text="CipherVault Locked", font=("Arial", 24, "bold")).pack(pady=(50, 20))
        
        self.pwd_entry = ctk.CTkEntry(self, placeholder_text="Enter Master Password", show="*", width=250)
        self.pwd_entry.pack(pady=10)
        
        self.error_label = ctk.CTkLabel(self, text="", text_color="red")
        self.error_label.pack()
        
        ctk.CTkButton(self, text="Unlock", command=self.unlock_vault).pack(pady=20)
        
        # Bind tombol Enter ke fungsi unlock
        self.pwd_entry.bind("<Return>", lambda event: self.unlock_vault())

    def unlock_vault(self):
        pwd = self.pwd_entry.get()
        
        # 1. Ambil Hash dan Salt dari database
        config = db_manager.get_vault_config()
        if not config:
            self.error_label.configure(text="Database Error!")
            return
            
        master_hash, salt = config
        
        # 2. Verifikasi Password dengan Argon2
        if crypto_logic.verify_master_password(master_hash, pwd):
            # 3. Jika sukses, buat Session Key (DEK) pakai Scrypt
            self.master.session_key = crypto_logic.derive_encryption_key(pwd, salt)
            del pwd
            self.master.switch_frame(DashboardFrame)
        else:
            self.error_label.configure(text="Access Denied. Incorrect Password.")

class DashboardFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        
        self.master.geometry("700x500")
        self.master.resizable(True, True)
        
        # Header Area
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(self.header_frame, text="My Secure Vault", font=("Arial", 24, "bold")).pack(side="left")
        ctk.CTkButton(self.header_frame, text="+ Add Password", command=self.open_add_modal).pack(side="right")
        
        # Area Daftar Kredensial (Scrollable)
        self.list_frame = ctk.CTkScrollableFrame(self)
        self.list_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Load data saat dashboard pertama kali dibuka
        self.load_credentials()

    def open_add_modal(self):
        AddPasswordModal(self.master, dashboard_instance=self)

    def load_credentials(self):
        """Mengambil data dari DB dan menampilkannya di UI."""
        # Bersihkan list frame terlebih dahulu (agar tidak duplikat saat di-refresh)
        for widget in self.list_frame.winfo_children():
            widget.destroy()
            
        credentials = db_manager.get_all_credentials()
        
        if not credentials:
            ctk.CTkLabel(self.list_frame, text="Your vault is empty. Add a password!").pack(pady=50)
            return
            
        for cred in credentials:
            cred_id, website, username, encrypted_password, nonce, tag = cred
            self.create_credential_row(website, username, encrypted_password, nonce)

    def create_credential_row(self, website, username, encrypted_password, nonce):
        """Membuat satu baris UI untuk setiap kredensial."""
        row = ctk.CTkFrame(self.list_frame)
        row.pack(fill="x", pady=5, padx=5)
        
        info_label = ctk.CTkLabel(row, text=f"{website}  |  {username}", font=("Arial", 14))
        info_label.pack(side="left", padx=15, pady=10)
        
        # Tombol Copy menggunakan Lambda untuk "membungkus" data spesifik baris ini
        copy_btn = ctk.CTkButton(
            row, 
            text="Copy Password", 
            width=100,
            command=lambda c=encrypted_password, n=nonce: self.copy_to_clipboard(c, n)
        )
        copy_btn.pack(side="right", padx=15, pady=10)

    def copy_to_clipboard(self, ciphertext, nonce):
        """Mendekripsi password dan menyalinnya ke clipboard OS."""
        try:
            # Dekripsi menggunakan Session Key (DEK)
            plaintext_password = crypto_logic.decrypt_data(
                self.master.session_key, 
                nonce, 
                ciphertext
            )
            
            # Perintah Tkinter untuk copy ke clipboard
            self.master.clipboard_clear()
            self.master.clipboard_append(plaintext_password)
            self.master.update() # Memastikan clipboard ter-update
            
            # Feedback visual singkat (optional)
            messagebox.showinfo("Success", "Password copied to clipboard securely!")
            
            # Hapus plaintext dari memori fungsi secepatnya
            del plaintext_password
            
        except Exception as e:
            # Jika integritas GCM gagal (misal file .db diedit manual via DB Browser)
            messagebox.showerror("Security Alert", "Decryption failed! Data may be corrupted or tampered with.")

class AddPasswordModal(ctk.CTkToplevel):
    def __init__(self, master_app, dashboard_instance):
        super().__init__(master_app)
        self.master_app = master_app
        self.dashboard_instance = dashboard_instance
        self.title("Add New Password")
        self.geometry("450x600") # Diperbesar untuk menampung fitur baru
        self.grab_set() 

        # --- Form Inputs ---
        self.website_entry = ctk.CTkEntry(self, placeholder_text="Website (e.g., github.com)", width=350)
        self.website_entry.pack(pady=(20, 10))

        self.username_entry = ctk.CTkEntry(self, placeholder_text="Username / Email", width=350)
        self.username_entry.pack(pady=10)

        self.password_entry = ctk.CTkEntry(self, placeholder_text="Password", show="*", width=350)
        self.password_entry.pack(pady=10)
        
        # Binding event: setiap kali user mengetik, cek kekuatannya
        self.password_entry.bind("<KeyRelease>", self.update_strength_meter)

        # --- Strength Meter ---
        self.strength_label = ctk.CTkLabel(self, text="Strength: Very Weak", text_color="gray")
        self.strength_label.pack()
        
        self.strength_bar = ctk.CTkProgressBar(self, width=350, height=10)
        self.strength_bar.set(0) # Mulai dari 0
        self.strength_bar.pack(pady=(0, 20))

        # --- Password Generator Controls ---
        gen_frame = ctk.CTkFrame(self, fg_color="transparent")
        gen_frame.pack(fill="x", padx=40)
        
        self.len_label = ctk.CTkLabel(gen_frame, text="Length: 16")
        self.len_label.pack(anchor="w")
        
        self.length_slider = ctk.CTkSlider(gen_frame, from_=8, to=32, number_of_steps=24, command=self.update_slider_label)
        self.length_slider.set(16)
        self.length_slider.pack(fill="x", pady=(0, 10))

        self.gen_btn = ctk.CTkButton(self, text="🎲 Generate Secure Password", fg_color="#2b825b", hover_color="#1e5c40", command=self.auto_generate)
        self.gen_btn.pack(pady=10)

        # --- Tombol Save ---
        self.save_btn = ctk.CTkButton(self, text="💾 Save to Vault", command=self.save_credential)
        self.save_btn.pack(pady=30)

    def update_slider_label(self, value):
        self.len_label.configure(text=f"Length: {int(value)}")

    def auto_generate(self):
        """Membuat password baru, memasukkannya ke entry, dan mengupdate meteran."""
        length = int(self.length_slider.get())
        new_pwd = utils.generate_secure_password(length=length)
        
        # Tampilkan teks password (hapus mode show="*") agar user bisa melihat apa yang digenerate
        self.password_entry.configure(show="")
        self.password_entry.delete(0, 'end')
        self.password_entry.insert(0, new_pwd)
        
        self.update_strength_meter()

    def update_strength_meter(self, event=None):
        """Menghitung entropy dan mengubah warna/panjang progress bar."""
        pwd = self.password_entry.get()
        entropy = utils.calculate_entropy(pwd)
        
        # Klasifikasi Entropy (Standard InfoSec)
        # < 50: Weak, 50-70: Reasonable, 70-90: Strong, > 90: Very Strong
        if entropy == 0:
            self.strength_bar.set(0)
            self.strength_bar.configure(progress_color="gray")
            self.strength_label.configure(text="Strength: None", text_color="gray")
        elif entropy < 50:
            self.strength_bar.set(0.25)
            self.strength_bar.configure(progress_color="#ff4a4a") # Merah
            self.strength_label.configure(text=f"Strength: Weak ({int(entropy)} bits)", text_color="#ff4a4a")
        elif entropy < 70:
            self.strength_bar.set(0.5)
            self.strength_bar.configure(progress_color="#ffa500") # Orange
            self.strength_label.configure(text=f"Strength: Fair ({int(entropy)} bits)", text_color="#ffa500")
        elif entropy < 90:
            self.strength_bar.set(0.75)
            self.strength_bar.configure(progress_color="#2b825b") # Hijau
            self.strength_label.configure(text=f"Strength: Strong ({int(entropy)} bits)", text_color="#2b825b")
        else:
            self.strength_bar.set(1.0)
            self.strength_bar.configure(progress_color="#00ffff") # Cyan / Very Strong
            self.strength_label.configure(text=f"Strength: Excellent ({int(entropy)} bits)", text_color="#00ffff")

    def save_credential(self):
        # [KODE SAMA SEPERTI SEBELUMNYA]
        website = self.website_entry.get()
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not website or not username or not password:
            messagebox.showwarning("Input Error", "All fields are required!")
            return

        try:
            nonce, ciphertext = crypto_logic.encrypt_data(self.master_app.session_key, password)
            db_manager.add_credential(website, username, ciphertext, nonce, tag="General")
            
            # Kembalikan mode sensor sebelum dihapus dari memori
            self.password_entry.configure(show="*")
            del password 
            
            self.dashboard_instance.load_credentials()
            self.destroy()
            
        except Exception as e:
            messagebox.showerror("Encryption Error", f"An error occurred: {str(e)}")

if __name__ == "__main__":
    app = CipherVaultApp()
    app.mainloop()