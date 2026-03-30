from flask import render_template, request, redirect, url_for, session, flash
from models.kasus import Kasus
from models.admin import Admin
from models.bobot import Bobot
from models.database import Database  # ← TAMBAHAN: Import Database
from datetime import datetime

class AdminController: # Class yang mengatur semua reques dari admin

    @staticmethod
    def get_dropdown_data(): # Fungsi ini untuk ambil data dropdown, biar tidak berulang

        db = Database()
        connection = db.get_connection()
        cur = connection.cursor() # Helper method untuk ambil data dropdown dari database, Dipakai di tambah_kasus dan edit_kasus
        
        cur.execute("SELECT id_bidang, nama_bidang FROM bidang ORDER BY nama_bidang") # Ambil semua bidang
        bidang_list = cur.fetchall()

        cur.execute("SELECT id_lokasi, nama_lokasi FROM lokasi ORDER BY nama_lokasi") # Ambil semua lokasi
        lokasi_list = cur.fetchall()

        cur.execute("SELECT id_kecamatan, nama_kecamatan FROM kecamatan ORDER BY nama_kecamatan") # Ambil semua kecamatan
        kecamatan_list = cur.fetchall()

        cur.close()
        connection.close()

        return bidang_list, lokasi_list, kecamatan_list
    
    @staticmethod
    def login():

        if request.method == 'POST':
            username = request.form['username']
            password = request.form['password']

            admin = Admin.authenticate(username, password)

            if admin:
                session['admin_logged_in'] = True
                session['admin_username'] = username
                session['admin_id'] = admin.id

                flash('Login berhasil!', 'success')
                return redirect(url_for('dashboard'))
            else:
                flash('Username atau password salah!', 'danger')

        return render_template('login.html')

    @staticmethod
    def logout():
      
        session.clear()
        flash('Anda telah logout.', 'info')
        return redirect(url_for('home'))

    @staticmethod
    def dashboard():
        
        if 'admin_logged_in' not in session:
            flash('Silakan login terlebih dahulu.', 'warning')
            return redirect(url_for('login'))

        kasus_list = Kasus.get_all()

        return render_template('dashboard.html', kasus_list=kasus_list, now=datetime.now)

    @staticmethod
    def tambah_kasus():
        
        if 'admin_logged_in' not in session:
            return redirect(url_for('login'))

        if request.method == 'POST':
            try:
                kasus_baru = Kasus(
                    modal=int(request.form['modal']),
                    bidang_usaha=int(request.form['id_bidang']), # Update Pakai ID
                    lokasi_usaha=int(request.form['id_lokasi']), # Update Pakai ID
                    kecamatan_usaha=int(request.form['id_kecamatan']), # Update Pakai ID
                    tingkat_persaingan=request.form['persaingan'],
                    resiko=request.form['risiko']
                )

                kasus_baru.save()

                flash('Kasus berhasil ditambahkan!', 'success')
                return redirect(url_for('dashboard'))

            except Exception as e:
                flash(f'Gagal menambah kasus: {str(e)}', 'danger')

        bidang_list, lokasi_list, kecamatan_list = AdminController.get_dropdown_data() # Update Kirim data dropdown ke render_template

        return render_template('tambah_kasus.html',
                             bidang_list=bidang_list,
                             lokasi_list=lokasi_list,
                             kecamatan_list=kecamatan_list)

    @staticmethod
    def edit_kasus(kasus_id):
        
        if 'admin_logged_in' not in session:
            return redirect(url_for('login'))

        kasus = Kasus.get_by_id(kasus_id)

        if not kasus:
            flash('Kasus tidak ditemukan!', 'danger')
            return redirect(url_for('dashboard'))

        if request.method == 'POST':
            try:
                kasus.modal = int(request.form['modal'])
                kasus.bidang_usaha = int(request.form['id_bidang'])        # Update Pakai ID
                kasus.lokasi_usaha = int(request.form['id_lokasi'])        # Update Pakai ID
                kasus.kecamatan_usaha = int(request.form['id_kecamatan'])  # Update Pakai ID
                kasus.tingkat_persaingan = request.form['persaingan']
                kasus.resiko = request.form['risiko']

                kasus.update()

                flash('Kasus berhasil diupdate!', 'success')
                return redirect(url_for('dashboard'))

            except Exception as e:
                flash(f'Gagal mengupdate: {str(e)}', 'danger')

        bidang_list, lokasi_list, kecamatan_list = AdminController.get_dropdown_data() # Kirim data dropdown ke template

        return render_template('edit_kasus.html',
                             kasus=kasus,
                             bidang_list=bidang_list,
                             lokasi_list=lokasi_list,
                             kecamatan_list=kecamatan_list)

    @staticmethod
    def hapus_kasus(kasus_id):
        
        if 'admin_logged_in' not in session:
            return redirect(url_for('login'))

        try:
            Kasus.delete(kasus_id)
            flash('Kasus berhasil dihapus!', 'success')
        except Exception as e:
            flash(f'Gagal menghapus: {str(e)}', 'danger')

        return redirect(url_for('dashboard'))

    @staticmethod
    def pengaturan_bobot():
        
        if 'admin_logged_in' not in session:
            return redirect(url_for('login'))

        bobot = Bobot.get()

        if request.method == 'POST':
            try:
                bobot.bobot_modal = float(request.form['modal'])
                bobot.bobot_bidang = float(request.form['bidang'])
                bobot.bobot_lokasi = float(request.form['lokasi'])
                bobot.bobot_kecamatan = float(request.form['kecamatan'])

                if not bobot.validate():
                    total = bobot.bobot_modal + bobot.bobot_bidang + bobot.bobot_lokasi + bobot.bobot_kecamatan
                    flash(f'Total bobot harus = 1.0 (sekarang: {total:.2f})', 'danger')
                    return redirect(url_for('pengaturan_bobot'))

                bobot.save()
                flash('Bobot berhasil diupdate!', 'success')

            except Exception as e:
                flash(f'Gagal mengupdate bobot: {str(e)}', 'danger')

        return render_template('pengaturan_bobot.html', bobot=bobot)