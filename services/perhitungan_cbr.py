from models.kasus import Kasus
from models.bobot import Bobot

class PerhitunganCBR: #Class inti untuk perhitungan CBR
    def __init__(self, modal, bidang, lokasi, kecamatan):
        self.modal = modal
        self.bidang = bidang
        self.lokasi = lokasi
        self.kecamatan = kecamatan

        self.input_user = { # simpan input user untuk ditampilkan di halaman hasil
            'modal': modal,
            'bidang': bidang,
            'lokasi': lokasi,
            'kecamatan': kecamatan
        }
        
        self.bobot = Bobot.get()  # Setiap kali PerhitunganCBR dibuat, ambil bobot terbaru dari database
    
    def hitung_similarity_modal(self, modal_lama):
        if modal_lama == 0: #jika modal lama bernilai 0, maka kembalikan nilai 0
            return 0
        
        selisih = abs(self.modal - modal_lama) #abs=absolut(nilai mutlak)
        similarity = 1 - (selisih / max(self.modal, modal_lama))
        
        return max(0, similarity) #0 disini memastikan agar tidak ada hasil yang -
    
    def hitung_similarity_string(self, str_baru, str_lama):
        if str_baru and str_lama:
            return 1 if str_baru.strip().lower() == str_lama.strip().lower() else 0
        return 0
    
    def hitung_total_similarity(self, kasus):
        sim_modal = self.hitung_similarity_modal(kasus.modal) #ambil hasil perhitungan similarity modal
        sim_bidang = self.hitung_similarity_string(self.bidang, kasus.bidang_usaha) #ambil hasil perhitungan similarity bidang
        sim_lokasi = self.hitung_similarity_string(self.lokasi, kasus.lokasi_usaha) #ambil hasil perhitungan similarity lokasi
        sim_kecamatan = self.hitung_similarity_string(self.kecamatan, kasus.kecamatan_usaha) #ambil hasil perhitungan similarity kecamatan
        
        bobot_dict = self.bobot.to_dict() #ambil bobot dari dictionary database
        
        total_similarity = ( #rumus similarity total
            (sim_modal * bobot_dict['modal']) +
            (sim_bidang * bobot_dict['bidang']) +
            (sim_lokasi * bobot_dict['lokasi']) +
            (sim_kecamatan * bobot_dict['kecamatan'])
        )

        detail = { # untuk detail per atribut tabel perhitungan
            'sim_modal'      : round(sim_modal, 4),
            'sim_bidang'     : round(sim_bidang, 4),
            'sim_lokasi'     : round(sim_lokasi, 4),
            'sim_kecamatan'  : round(sim_kecamatan, 4),
            'bobot_modal'    : bobot_dict['modal'],
            'bobot_bidang'   : bobot_dict['bidang'],
            'bobot_lokasi'   : bobot_dict['lokasi'],
            'bobot_kecamatan': bobot_dict['kecamatan'],
        }
        
        return total_similarity, detail
    
    def prediksi_persaingan_risiko(self): #prediksi persaingan dan resiko ini berdasarkan lokasi usaha, digunakan ketika tidak ada kasus yang mirip atau null
        prediksi = { 
            'Rumah Pribadi': {
                'persaingan': 'Rendah',
                'risiko': 'Rendah'
            },
            'Ruko/Kios Sewa': {
                'persaingan': 'Tinggi',
                'risiko': 'Sedang'
            },
            'Pasar/Tradisional': {
                'persaingan': 'Tinggi',
                'risiko': 'Sedang'
            },
            'Online/Digital': {
                'persaingan': 'Tinggi',
                'risiko': 'Rendah'
            }
        }
        
        return prediksi.get(self.lokasi, {'persaingan': 'Sedang', 'risiko': 'Sedang'})
    
    def cari_top_rekomendasi(self, top_n=3): #Method untuk mencari TOP N kasus paling mirip 
       
        # STEP 1: PRE-PROCESSING
        kasus_list = Kasus.get_by_modal_range(self.modal, range_percent=0.3) # Ambil kasus dengan modal range ±30% dari modal user
        
        if not kasus_list: # Kalau tidak ada kasus yang sesuai range, gunakan prediksi
            prediksi = self.prediksi_persaingan_risiko()
            
            return [{
                'modal': self.modal,
                'bidang': self.bidang,
                'lokasi': self.lokasi,
                'kecamatan': self.kecamatan,
                'persaingan': prediksi['persaingan'],
                'risiko': prediksi['risiko'],
                'similarity': 0.5,
                'status': 'prediksi'
            }]
        
        # STEP 2 & 3: RETRIEVE & REUSE
        hasil_similarity = []
        
        for kasus in kasus_list:
            total_sim, detail_sim = self.hitung_total_similarity(kasus)

            persaingan_raw = kasus.tingkat_persaingan
            risiko_raw     = kasus.resiko

            persaingan = str(persaingan_raw).strip() if persaingan_raw and str(persaingan_raw).strip().lower() not in ['none', '', 'null'] else None
            risiko     = str(risiko_raw).strip()     if risiko_raw     and str(risiko_raw).strip().lower()     not in ['none', '', 'null'] else None

            # Kalau NULL → skip, hanya ambil kasus yang punya data lengkap
            if not persaingan or not risiko:
                continue

            hasil_similarity.append({
                'kasus'     : kasus,
                'similarity': total_sim,
                'detail_sim': detail_sim,
                'persaingan': persaingan,
                'risiko'    : risiko
            })

        # STEP 4: Urutkan dari similarity tertinggi
        if not hasil_similarity:
            return []

        hasil_similarity.sort(key=lambda x: x['similarity'], reverse=True)

        # Ambil TOP N dengan bidang yang berbeda-beda
        top_kasus = []
        bidang_sudah_dipilih = set()

        for item in hasil_similarity:
            bidang = item['kasus'].bidang_usaha.strip().lower()
            if bidang not in bidang_sudah_dipilih:
                top_kasus.append(item)
                bidang_sudah_dipilih.add(bidang)
            if len(top_kasus) == top_n:
                break
        
        # STEP 5: Format hasil
        rekomendasi_list = []
        for item in top_kasus:
            kasus = item['kasus']
            rekomendasi_list.append({
                'input_modal'    : self.modal,  # Input user — untuk referensi tampilan
                'input_bidang'   : self.bidang,
                'input_lokasi'   : self.lokasi,
                'input_kecamatan': self.kecamatan,

                'modal'      : kasus.modal,  # Output rekomendasi — dari kasus lama
                'bidang'     : kasus.bidang_usaha,       # BIDANG yang direkomendasikan
                'lokasi'     : kasus.lokasi_usaha,
                'kecamatan'  : kasus.kecamatan_usaha,
                'persaingan' : item['persaingan'],        # dari kasus lama
                'risiko'     : item['risiko'],            # dari kasus lama

                'similarity' : item['similarity'],
                'detail_sim' : item['detail_sim'],        # TAMBAHAN BARU
                'status'     : 'dari_database'
            })
        
        return rekomendasi_list
    
    def buat_rekomendasi_lengkap(self): # Method untuk membuat rekomendasi dengan alternatif, 'utama': rekomendasi terbaik (similarity tertinggi), 'alternatif': list rekomendasi lainnya
        top_rekomendasi = self.cari_top_rekomendasi(top_n=3)
        
        if not top_rekomendasi:
        # Tidak pakai prediksi lagi, return kosong + pesan
            return {
                'utama'     : None,
                'alternatif': [],
                'input_user': self.input_user,  # ← TAMBAHAN BARU
                'pesan'     : 'Tidak ditemukan kasus yang mirip di database.'
            }
        
        return {
            'utama'     : top_rekomendasi[0],
            'alternatif': top_rekomendasi[1:] if len(top_rekomendasi) > 1 else [],
            'input_user': self.input_user   # ← TAMBAHAN BARU
        }
    
    @staticmethod
    def simpan_rekomendasi(rekomendasi): # Simpan rekomendasi sebagai kasus baru ke database
       
        from models.kasus import Kasus
        from models.database import Database
        
        # Validasi Pastikan semua ID ada
        if not rekomendasi.get('id_bidang'):
            raise ValueError("id_bidang tidak ada di data rekomendasi!")
        
        if not rekomendasi.get('id_lokasi'):
            raise ValueError("id_lokasi tidak ada di data rekomendasi!")
        
        if not rekomendasi.get('id_kecamatan'):
            raise ValueError("id_kecamatan tidak ada di data rekomendasi!")
        
        # Validasi Cek apakah ID valid di database
        db = Database()
        connection = db.get_connection()
        cur = connection.cursor()
        
        
        cur.execute("SELECT id_bidang FROM bidang WHERE id_bidang = %s", (rekomendasi.get('id_bidang'),)) # Cek bidang ada di database
        if not cur.fetchone():
            cur.close()
            connection.close()
            raise ValueError(f"ID Bidang {rekomendasi.get('id_bidang')} tidak ditemukan!")
        
        
        cur.execute("SELECT id_lokasi FROM lokasi WHERE id_lokasi = %s", (rekomendasi.get('id_lokasi'),)) # Cek lokasi ada di database
        if not cur.fetchone():
            cur.close()
            connection.close()
            raise ValueError(f"ID Lokasi {rekomendasi.get('id_lokasi')} tidak ditemukan!")
        
        
        cur.execute("SELECT id_kecamatan FROM kecamatan WHERE id_kecamatan = %s", (rekomendasi.get('id_kecamatan'),)) # Cek kecamatan ada di database
        if not cur.fetchone():
            cur.close()
            connection.close()
            raise ValueError(f"ID Kecamatan {rekomendasi.get('id_kecamatan')} tidak ditemukan!")
        
        cur.close()
        connection.close()
        
        kasus = Kasus(
            modal=rekomendasi.get('modal'),
            bidang_usaha=rekomendasi.get('id_bidang'),       # ID integer
            lokasi_usaha=rekomendasi.get('id_lokasi'),       # ID integer
            kecamatan_usaha=rekomendasi.get('id_kecamatan'), # ID integer
            tingkat_persaingan=None,  # NULL (data yang diinputkan dari user)
            resiko=None               # NULL (data yang diinputkan dari user)
        )
        
        return kasus.save() # Simpan ke database