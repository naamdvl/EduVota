from config.database import Database
from mysql.connector import Error

class UserModel:
    def __init__(self):
        self.db = Database()
    
    def create_user(self, username, email, password, role='votante'):
        conn = self.db.get_connection()
        if conn is None:
            raise Exception("No se pudo conectar a la base de datos")
            
        try:
            cursor = conn.cursor()
            query = """
                INSERT INTO usuarios (nombre, email, contraseña, rol) 
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(query, (username, email, password, role))
            conn.commit()
            return cursor.lastrowid
        except Error as e:
            print(f"Error en create_user: {e}")
            return False
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()
    
    def get_user_by_email(self, email):
        conn = self.db.get_connection()
        if conn is None:
            raise Exception("No se pudo conectar a la base de datos")
            
        try:
            cursor = conn.cursor(dictionary=True)
            query = "SELECT * FROM usuarios WHERE email = %s"
            cursor.execute(query, (email,))
            return cursor.fetchone()
        except Error as e:
            print(f"Error en get_user_by_email: {e}")
            return None
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()
    
    def verify_user(self, email, password):
        user = self.get_user_by_email(email)
        if user:
            return user['contraseña'] == password
        return False
    
    def get_user_by_id(self, user_id):
        conn = self.db.get_connection()
        if conn is None:
            raise Exception("No se pudo conectar a la base de datos")
            
        try:
            cursor = conn.cursor(dictionary=True)
            query = "SELECT * FROM usuarios WHERE id = %s"
            cursor.execute(query, (user_id,))
            return cursor.fetchone()
        except Error as e:
            print(f"Error en get_user_by_id: {e}")
            return None
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()