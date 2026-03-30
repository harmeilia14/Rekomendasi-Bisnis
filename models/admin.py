from models.database import Database
from werkzeug.security import generate_password_hash, check_password_hash

class Admin:
    def __init__(self, id=None, username=None, password=None): # Constructor untuk Class Admin
       
        self.id = id
        self.username = username
        self.password = password
    
    def set_password(self, plain_password): # Method untuk set password (akan di-hash otomatis)
        
        self.password = generate_password_hash(plain_password)
    
    def check_password(self, plain_password): # Method untuk cek apakah password benar
    
        return check_password_hash(self.password, plain_password)
    
    @staticmethod
    def get_by_username(username): # Static method untuk ambil admin berdasarkan username
        
        db = Database()
        connection = db.get_connection()
        cur = connection.cursor()
        
        cur.execute("SELECT * FROM admin WHERE username = %s", (username,))
        row = cur.fetchone()
        cur.close()
        connection.close()
        
        if row:
            return Admin(
                id=row[0],
                username=row[1],
                password=row[2]
            )
        return None
    
    @staticmethod
    def authenticate(username, password): # Static method untuk autentikasi admin
       
        admin = Admin.get_by_username(username)
        
        if admin and admin.check_password(password):
            return admin
        return None