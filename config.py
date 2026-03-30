class Config:
    """
    Class untuk menyimpan konfigurasi aplikasi
    Seperti pengaturan database, secret key, dll
    """
    
    # Secret key untuk session
    SECRET_KEY = 'kunci_rahasia_ganti_ini_123'
    
    # Konfigurasi MySQL
    MYSQL_HOST = 'localhost'
    MYSQL_USER = 'root'              # Sesuaikan dengan MySQL kamu
    MYSQL_PASSWORD = ''              # Kalau ada password, isi di sini
    MYSQL_DB = 'umkm_rekomendasi'
    
    # Pengaturan lain (opsional)
    DEBUG = True  # Untuk development, ubah jadi False untuk production