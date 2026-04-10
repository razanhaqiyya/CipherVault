@echo off
echo ==========================================
echo  Memulai Instalasi CipherVault...
echo ==========================================

echo [1/3] Membuat Virtual Environment (venv)...
python -m venv venv

echo [2/3] Mengaktifkan venv dan memperbarui pip...
call venv\Scripts\activate.bat
python -m pip install --upgrade pip

echo [3/3] Menginstal library dari requirements.txt...
pip install -r requirements.txt

echo ==========================================
echo  Instalasi Selesai! 
echo  Silakan jalankan 'Start_CipherVault.bat'
echo ==========================================
pause