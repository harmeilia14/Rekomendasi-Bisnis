from models.database import Database
from datetime import datetime

class Kasus: # Class untuk merepresentasikan data kasus UMKM
    
    def __init__(self, id=None, modal=None, bidang_usaha=None, 
                 lokasi_usaha=None, kecamatan_usaha=None,
                 created_at=None, tingkat_persaingan=None, resiko=None):
      
        self.id = id
        self.modal = modal
        self.bidang_usaha = bidang_usaha
        self.lokasi_usaha = lokasi_usaha
        self.kecamatan_usaha = kecamatan_usaha
        self.created_at = created_at or datetime.now()
        self.tingkat_persaingan = tingkat_persaingan
        self.resiko = resiko
    
    def save(self): # Method untuk menyimpan kasus ke database
        
        db = Database()
        connection = db.get_connection()
        cur = connection.cursor()
        
        query = """
            INSERT INTO kasus 
            (modal, id_bidang, id_lokasi, id_kecamatan, resiko, tingkat_persaingan, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """

        cur.execute(query, (
            self.modal,
            self.bidang_usaha,      # id_bidang
            self.lokasi_usaha,      # id_lokasi
            self.kecamatan_usaha,   # id_kecamatan
            self.resiko,
            self.tingkat_persaingan,
            self.created_at
        ))
        
        connection.commit()
        cur.close()
        connection.close()
        
        return True
    
    def update(self): # Method untuk update kasus yang sudah ada
        
        db = Database()
        connection = db.get_connection()
        cur = connection.cursor()
        
        query = """
            UPDATE kasus 
            SET modal=%s,
                id_bidang=%s,
                id_lokasi=%s,
                id_kecamatan=%s,
                tingkat_persaingan=%s,
                resiko=%s
            WHERE id_kasus=%s
        """

        cur.execute(query, (
            self.modal,
            self.bidang_usaha,
            self.lokasi_usaha,
            self.kecamatan_usaha,
            self.tingkat_persaingan,
            self.resiko,
            self.id
        ))
        
        connection.commit()
        cur.close()
        connection.close()
        
        return True
    
    @staticmethod
    def get_all(): # Static method untuk ambil semua kasus dari database
     
        db = Database()
        connection = db.get_connection()
        cur = connection.cursor()

        query = """
            SELECT 
                k.id_kasus,
                k.modal,
                b.nama_bidang,
                l.nama_lokasi,
                kc.nama_kecamatan,
                k.resiko,
                k.tingkat_persaingan,
                k.created_at
            FROM kasus k
            LEFT JOIN bidang b ON k.id_bidang = b.id_bidang
            LEFT JOIN lokasi l ON k.id_lokasi = l.id_lokasi
            LEFT JOIN kecamatan kc ON k.id_kecamatan = kc.id_kecamatan
            ORDER BY k.created_at DESC
        """

        cur.execute(query)
        rows = cur.fetchall()

        cur.close()
        connection.close()

        kasus_list = []
        for row in rows:
            kasus = Kasus(
                id=row[0],
                modal=row[1],
                bidang_usaha=row[2],
                lokasi_usaha=row[3],
                kecamatan_usaha=row[4],
                resiko=row[5],
                tingkat_persaingan=row[6],
                created_at=row[7]
            )
            kasus_list.append(kasus)

        return kasus_list

    @staticmethod 
    def get_by_id(kasus_id): # Static method untuk ambil kasus berdasarkan ID
        
        db = Database()
        connection = db.get_connection()
        cur = connection.cursor()

        query = """
            SELECT 
                k.id_kasus,
                k.modal,
                b.nama_bidang,
                l.nama_lokasi,
                kc.nama_kecamatan,
                k.resiko,
                k.tingkat_persaingan,
                k.created_at
            FROM kasus k
            LEFT JOIN bidang b ON k.id_bidang = b.id_bidang
            LEFT JOIN lokasi l ON k.id_lokasi = l.id_lokasi
            LEFT JOIN kecamatan kc ON k.id_kecamatan = kc.id_kecamatan
            WHERE k.id_kasus = %s
        """

        cur.execute(query, (kasus_id,))
        row = cur.fetchone()

        cur.close()
        connection.close()

        if row:
            return Kasus(
                id=row[0],
                modal=row[1],
                bidang_usaha=row[2],
                lokasi_usaha=row[3],
                kecamatan_usaha=row[4],
                resiko=row[5],
                tingkat_persaingan=row[6],
                created_at=row[7]
            )

        return None

    @staticmethod 
    def delete(kasus_id): # Static method untuk hapus kasus
       
        db = Database()
        connection = db.get_connection()
        cur = connection.cursor()
        
        cur.execute("DELETE FROM kasus WHERE id_kasus = %s", (kasus_id,))
        connection.commit()
        cur.close()
        connection.close()
        
        return True
    
    @staticmethod
    def get_by_modal_range(modal, range_percent=0.3): # Static method untuk ambil kasus berdasarkan range modal
        
        db = Database()
        connection = db.get_connection()
        cur = connection.cursor()

        batas_bawah = modal * (1 - range_percent)
        batas_atas = modal * (1 + range_percent)

        query = """
            SELECT 
                k.id_kasus,
                k.modal,
                b.nama_bidang,
                l.nama_lokasi,
                kc.nama_kecamatan,
                k.resiko,
                k.tingkat_persaingan,
                k.created_at
            FROM kasus k
            LEFT JOIN bidang b ON k.id_bidang = b.id_bidang
            LEFT JOIN lokasi l ON k.id_lokasi = l.id_lokasi
            LEFT JOIN kecamatan kc ON k.id_kecamatan = kc.id_kecamatan
            WHERE k.modal BETWEEN %s AND %s
            ORDER BY k.created_at DESC
        """

        cur.execute(query, (batas_bawah, batas_atas))
        rows = cur.fetchall()

        cur.close()
        connection.close()

        kasus_list = []
        for row in rows:
            kasus = Kasus(
                id=row[0],
                modal=row[1],
                bidang_usaha=row[2],
                lokasi_usaha=row[3],
                kecamatan_usaha=row[4],
                resiko=row[5],
                tingkat_persaingan=row[6],
                created_at=row[7]
            )
            kasus_list.append(kasus)

        return kasus_list
