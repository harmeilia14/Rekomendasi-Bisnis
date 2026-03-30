from flask import render_template, request, redirect, url_for, session, flash
from services.perhitungan_cbr import PerhitunganCBR
from models.database import Database

class UserController:
   
    @staticmethod
    def home():
        return render_template('home.html')
    
    @staticmethod
    def tentang_sistem():
        return render_template('tentang_sistem.html')
    
    @staticmethod
    def index():
        db = Database()
        connection = db.get_connection()
        cur = connection.cursor()
        
        cur.execute("SELECT id_bidang, nama_bidang FROM bidang ORDER BY nama_bidang")
        bidang_list = cur.fetchall()
        
        cur.execute("SELECT id_lokasi, nama_lokasi FROM lokasi ORDER BY nama_lokasi")
        lokasi_list = cur.fetchall()
        
        cur.execute("SELECT id_kecamatan, nama_kecamatan FROM kecamatan ORDER BY nama_kecamatan")
        kecamatan_list = cur.fetchall()
        
        cur.close()
        connection.close()
        
        return render_template('index.html',
                             bidang_list=bidang_list,
                             lokasi_list=lokasi_list,
                             kecamatan_list=kecamatan_list)
    
    @staticmethod
    def proses():
        try:
            modal        = int(request.form['modal'].replace('.', '').replace(',', '').strip())
            id_bidang    = int(request.form['id_bidang'])
            id_lokasi    = int(request.form['id_lokasi'])
            id_kecamatan = int(request.form['id_kecamatan'])

            db = Database()
            connection = db.get_connection()
            cur = connection.cursor()

            cur.execute("SELECT nama_bidang FROM bidang WHERE id_bidang = %s", (id_bidang,))
            result = cur.fetchone()
            bidang = result[0] if result else None

            cur.execute("SELECT nama_lokasi FROM lokasi WHERE id_lokasi = %s", (id_lokasi,))
            result = cur.fetchone()
            lokasi = result[0] if result else None

            cur.execute("SELECT nama_kecamatan FROM kecamatan WHERE id_kecamatan = %s", (id_kecamatan,))
            result = cur.fetchone()
            kecamatan = result[0] if result else None

            cur.close()
            connection.close()

            if not all([bidang, lokasi, kecamatan]):
                flash('Data tidak valid! Silakan pilih ulang.', 'danger')
                return redirect(url_for('index'))

            cbr = PerhitunganCBR(
                modal=modal,
                bidang=bidang,
                lokasi=lokasi,
                kecamatan=kecamatan
            )

            hasil_lengkap = cbr.buat_rekomendasi_lengkap()

            # Simpan ke session saja — TIDAK ada yang disimpan ke database
            # Data hanya bertambah ketika admin tambah data manual
            session['rekomendasi'] = hasil_lengkap

            return redirect(url_for('hasil'))

        except Exception as e:
            import traceback
            traceback.print_exc()
            flash(f'Terjadi kesalahan: {str(e)}', 'danger')
            return redirect(url_for('index'))
        
    @staticmethod
    def hasil():
        if 'rekomendasi' not in session:
            flash('Silakan lakukan pencarian rekomendasi terlebih dahulu.', 'warning')
            return redirect(url_for('index'))
        
        data_rekomendasi = session['rekomendasi']
        return render_template('hasil.html', data=data_rekomendasi)

    @staticmethod
    def download_pdf():
        from flask import send_file
        from io import BytesIO
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
        from datetime import datetime
        
        if 'rekomendasi' not in session:
            flash('Tidak ada data rekomendasi untuk didownload.', 'danger')
            return redirect(url_for('index'))
        
        try:
            data       = session['rekomendasi']
            utama      = data.get('utama')
            alternatif = data.get('alternatif', [])
            input_user = data.get('input_user', {})
            
            buffer = BytesIO()
            p = canvas.Canvas(buffer, pagesize=letter)
            width, height = letter
            
            # Judul
            p.setFont("Helvetica-Bold", 18)
            p.drawString(50, height - 50, "Hasil Rekomendasi Bisnis UMKM")
            p.line(50, height - 60, width - 50, height - 60)
            
            p.setFont("Helvetica", 10)
            p.drawString(50, height - 80, f"Tanggal: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}")
            p.drawString(50, height - 95, "Metode: Case-Based Reasoning (CBR)")

            y = height - 130

            # DATA INPUT USER
            p.setFont("Helvetica-Bold", 13)
            p.drawString(50, y, "DATA INPUT USER")
            y -= 5
            p.line(50, y, width - 50, y)
            y -= 20

            p.setFont("Helvetica", 11)
            p.drawString(50, y, f"Modal Awal   : Rp {input_user.get('modal', 0):,}")
            y -= 18
            p.drawString(50, y, f"Bidang Usaha : {input_user.get('bidang', '-')}")
            y -= 18
            p.drawString(50, y, f"Lokasi Usaha : {input_user.get('lokasi', '-')}")
            y -= 18
            p.drawString(50, y, f"Kecamatan    : {input_user.get('kecamatan', '-')}")
            y -= 30

            if utama:
                # REKOMENDASI UTAMA
                p.setFont("Helvetica-Bold", 13)
                p.drawString(50, y, "REKOMENDASI UTAMA")
                y -= 5
                p.line(50, y, width - 50, y)
                y -= 20

                p.setFont("Helvetica", 11)
                p.drawString(50, y, f"Bidang Rekomendasi : {utama.get('bidang', '-')}")
                y -= 18
                p.drawString(50, y, f"Modal              : Rp {utama.get('modal', 0):,}")
                y -= 18
                p.drawString(50, y, f"Lokasi             : {utama.get('lokasi', '-')}")
                y -= 18
                p.drawString(50, y, f"Kecamatan          : {utama.get('kecamatan', '-')}")
                y -= 18
                p.drawString(50, y, f"Tingkat Kecocokan  : {utama.get('similarity', 0):.2%}")
                y -= 18
                p.drawString(50, y, f"Tingkat Persaingan : {utama.get('persaingan', '-')}")
                y -= 18
                p.drawString(50, y, f"Tingkat Risiko     : {utama.get('risiko', '-')}")
                y -= 30

                # REKOMENDASI ALTERNATIF
                if alternatif:
                    p.setFont("Helvetica-Bold", 13)
                    p.drawString(50, y, "REKOMENDASI ALTERNATIF")
                    y -= 5
                    p.line(50, y, width - 50, y)
                    y -= 20

                    for idx, alt in enumerate(alternatif, 1):
                        if y < 120:
                            p.showPage()
                            y = height - 50

                        p.setFont("Helvetica-Bold", 11)
                        p.drawString(50, y, f"Alternatif {idx}: {alt.get('bidang', '-')}")
                        y -= 18

                        p.setFont("Helvetica", 10)
                        p.drawString(60, y, f"Modal     : Rp {alt.get('modal', 0):,}")
                        y -= 15
                        p.drawString(60, y, f"Lokasi    : {alt.get('lokasi', '-')}")
                        y -= 15
                        p.drawString(60, y, f"Kecamatan : {alt.get('kecamatan', '-')}")
                        y -= 15
                        p.drawString(60, y, f"Kecocokan : {alt.get('similarity', 0):.2%}")
                        y -= 15
                        p.drawString(60, y, f"Persaingan: {alt.get('persaingan', '-')} | Risiko: {alt.get('risiko', '-')}")
                        y -= 25

            # Footer
            p.setFont("Helvetica", 9)
            p.drawString(50, 30, "Dokumen ini digenerate oleh Sistem Rekomendasi UMKM — Metode: CBR")

            p.save()
            buffer.seek(0)

            return send_file(
                buffer,
                as_attachment=True,
                download_name=f'rekomendasi_umkm_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf',
                mimetype='application/pdf'
            )
            
        except Exception as e:
            flash(f'Gagal membuat PDF: {str(e)}', 'danger')
            return redirect(url_for('hasil'))