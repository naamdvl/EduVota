import mysql.connector
from mysql.connector import Error

class Database:
    def __init__(self):
        # Configuración para XAMPP (valores por defecto)
        self.config = {
            'host': 'localhost',
            'user': 'root',
            'password': '',
            'database': 'votaciones_escolares',
            'raise_on_warnings': True
        }
    
    def get_connection(self):
        try:
            connection = mysql.connector.connect(**self.config)
            print("✅ Conexión exitosa a MySQL")
            return connection
        except Error as e:
            print(f"❌ Error de conexión: {e}")
            return None