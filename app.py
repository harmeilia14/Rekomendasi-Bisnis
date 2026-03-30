# File utama aplikasi Flask, Menghubungkan semua controller dengan routes


from flask import Flask, render_template, request, jsonify
from flask_mysqldb import MySQL
import pymysql

# Import konfigurasi
from config import Config

# Import database
from models.database import Database

# Import controllers
from controllers.user_controller import UserController
from controllers.admin_controller import AdminController

# Install PyMySQL sebagai MySQLdb
pymysql.install_as_MySQLdb()

# Inisialisasi aplikasi Flask
app = Flask(__name__)

# Load konfigurasi dari Class Config
app.config.from_object(Config)

# Inisialisasi database
db = Database(app)

import os
# ===============================================
# ROUTES UNTUK USER (PUBLIK)
# ===============================================

@app.route('/')
def home():
    """Halaman utama"""
    return UserController.home()

@app.route('/tentang-sistem')
def tentang_sistem():
    """Halaman informasi sistem"""
    return UserController.tentang_sistem()

@app.route('/index')
def index():
    """Halaman form input rekomendasi"""
    return UserController.index()

@app.route('/proses', methods=['POST'])
def proses():
    """Proses pencarian rekomendasi"""
    return UserController.proses()

@app.route('/hasil')
def hasil():
    """Halaman hasil rekomendasi"""
    return UserController.hasil()

@app.route('/simpan-rekomendasi', methods=['POST'])
def simpan_rekomendasi():
    """Simpan hasil rekomendasi ke database"""
    return UserController.simpan_rekomendasi()

@app.route('/download-pdf')
def download_pdf():
    """Download hasil rekomendasi sebagai PDF"""
    return UserController.download_pdf()

# ===============================================
# ROUTES UNTUK ADMIN
# ===============================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Halaman dan proses login admin"""
    return AdminController.login()

@app.route('/logout')
def logout():
    """Logout admin"""
    return AdminController.logout()

@app.route('/dashboard')
def dashboard():
    """Dashboard admin"""
    return AdminController.dashboard()

@app.route('/tambah-kasus', methods=['GET', 'POST'])
def tambah_kasus():
    """Halaman dan proses tambah kasus"""
    return AdminController.tambah_kasus()

@app.route('/edit-kasus/<int:kasus_id>', methods=['GET', 'POST'])
def edit_kasus(kasus_id):
    """Halaman dan proses edit kasus"""
    return AdminController.edit_kasus(kasus_id)

@app.route('/hapus-kasus/<int:kasus_id>')
def hapus_kasus(kasus_id):
    """Hapus kasus"""
    return AdminController.hapus_kasus(kasus_id)

@app.route('/pengaturan-bobot', methods=['GET', 'POST'])
def pengaturan_bobot():
    """Halaman pengaturan bobot CBR"""
    return AdminController.pengaturan_bobot()

# ===============================================
# JALANKAN APLIKASI
# ===============================================

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))