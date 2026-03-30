import mysql.connector
from mysql.connector import pooling
from config import Config
 
class Database: #  Class untuk handle koneksi database menggunakan mysql-connector-python
    
    _instance = None
    _connection_pool = None
    
    def __new__(cls, app=None): #  Method khusus untuk membuat instance, Memastikan hanya ada 1 koneksi database
      
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
            
            # Buat connection pool
            if app:
                cls._connection_pool = pooling.MySQLConnectionPool(
                    pool_name="mypool",
                    pool_size=5,
                    host=app.config['MYSQL_HOST'],
                    user=app.config['MYSQL_USER'],
                    password=app.config['MYSQL_PASSWORD'],
                    database=app.config['MYSQL_DB']
                )
        
        return cls._instance
    
    def get_connection(self): # Method untuk mendapatkan koneksi database dari pool
       
        return self._connection_pool.get_connection()
    
    def get_cursor(self): #  Method untuk mendapatkan cursor database (Cursor digunakan untuk execute query)
        
        connection = self.get_connection()
        return connection.cursor()
    
    def execute_query(self, query, params=None, fetch_one=False, fetch_all=False, commit=False): # Helper method untuk execute query dengan lebih mudah
        
        connection = self.get_connection()
        cursor = connection.cursor()
        
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            if commit:
                connection.commit()
                return True
            
            if fetch_one:
                result = cursor.fetchone()
                cursor.close()
                connection.close()
                return result
            
            if fetch_all:
                result = cursor.fetchall()
                cursor.close()
                connection.close()
                return result
            
            cursor.close()
            connection.close()
            return None
            
        except Exception as e:
            if commit:
                connection.rollback()
            cursor.close()
            connection.close()
            raise e