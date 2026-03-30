from models.database import Database

class Bobot: # Class untuk merepresentasikan bobot CBR (Bobot disimpan di DATABASE supaya admin bisa mengubahnya tanpa harus edit)
    
    def __init__(self, id_bobot=None, bobot_modal=0.4, bobot_kecamatan=0.3, 
                 bobot_lokasi=0.2, bobot_bidang=0.1): #  Constructor untuk Class Bobot (Default values di sini hanya dipakai kalau tabel bobot masih kosong (belum ada data di database))
 
        self.id_bobot = id_bobot
        self.bobot_modal = bobot_modal
        self.bobot_bidang = bobot_bidang
        self.bobot_lokasi = bobot_lokasi
        self.bobot_kecamatan = bobot_kecamatan
    
    def save(self): # Method untuk menyimpan atau update bobot ke database
       
        db = Database()
        connection = db.get_connection()
        cur = connection.cursor()
        
        cur.execute("SELECT * FROM bobot LIMIT 1") # Cek apakah sudah ada bobot di database
        existing = cur.fetchone()
        
        if existing:  # existing[0] = nilai dari kolom pertama = id_bobot
            query = """
                UPDATE bobot 
                SET bobot_modal=%s, bobot_bidang=%s, 
                    bobot_lokasi=%s, bobot_kecamatan=%s
                WHERE id_bobot=%s
            """
            cur.execute(query, (
                self.bobot_modal,
                self.bobot_bidang,
                self.bobot_lokasi,
                self.bobot_kecamatan,
                existing[0]  # id_bobot dari hasil SELECT
            ))
        else:
            # Belum ada data, INSERT baru
            query = """
                INSERT INTO bobot 
                (bobot_modal, bobot_bidang, bobot_lokasi, bobot_kecamatan)
                VALUES (%s, %s, %s, %s)
            """
            cur.execute(query, (
                self.bobot_modal,
                self.bobot_bidang,
                self.bobot_lokasi,
                self.bobot_kecamatan
            ))
        
        connection.commit()
        cur.close()
        connection.close()
        
        return True
    
    @staticmethod
    def get(): # Static method untuk ambil bobot dari database (Ini yang dipanggil oleh PerhitunganCBR setiap kali menghitung similarity.)
        
        db = Database()
        connection = db.get_connection()
        cur = connection.cursor()
        
        cur.execute("SELECT * FROM bobot LIMIT 1")
        row = cur.fetchone()
        cur.close()
        connection.close()
        
        if row:
            return Bobot( # Ada data di database, return bobot dari database
                id_bobot=row[0],
                bobot_modal=float(row[1]),
                bobot_bidang=float(row[2]),
                bobot_lokasi=float(row[3]),
                bobot_kecamatan=float(row[4])
            )
        else:
            return Bobot() # Belum ada data di database, return default
    
    def to_dict(self): # Method untuk convert object Bobot jadi dictionary (Ini yang dipakai di perhitungan_cbr.py untuk mengakses bobot dengan format yang mudah)
       
        return {
            'modal': float(self.bobot_modal),
            'bidang': float(self.bobot_bidang),
            'lokasi': float(self.bobot_lokasi),
            'kecamatan': float(self.bobot_kecamatan)
        }
    
    def validate(self): # Method untuk validasi bobot (Total semua bobot harus = 1.0 (100%))
       
        total = self.bobot_modal + self.bobot_bidang + self.bobot_lokasi + self.bobot_kecamatan
        
        if abs(total - 1.0) < 0.01: # Toleransi 0.01 untuk floating point
            return True
        return False