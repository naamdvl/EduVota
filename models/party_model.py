from config.database import Database
from datetime import datetime

class Party:
    def __init__(self):
        self.db = Database()
    
    def get_all_parties(self):
        connection = self.db.get_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = "SELECT * FROM partidos ORDER BY fecha_inicio DESC"
        cursor.execute(query)
        parties = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return parties
    
    def get_active_parties(self):
        connection = None
        cursor = None
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor(dictionary=True)
            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            query = """
                SELECT * FROM partidos
                WHERE fecha_inicio <= %s AND fecha_fin >= %s
                ORDER BY fecha_inicio DESC
            """
            cursor.execute(query, (now, now))
            parties = cursor.fetchall()

            return parties if parties else []

        except Exception as e:
            print(f"Error getting active parties: {e}")
            return []
        finally:
            if cursor:
                cursor.close()
            if connection and connection.is_connected():
                connection.close()
    
    def get_party_by_id(self, party_id):
        connection = self.db.get_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = "SELECT * FROM partidos WHERE id = %s"
        cursor.execute(query, (party_id,))
        party = cursor.fetchone()
        
        cursor.close()
        connection.close()
        
        return party
    
    def create_party(self, name, description, start_date, end_date):
        connection = self.db.get_connection()
        cursor = connection.cursor()
        
        query = """
            INSERT INTO partidos (nombre, descripcion, fecha_inicio, fecha_fin)
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(query, (name, description, start_date, end_date))
        connection.commit()
        
        cursor.close()
        connection.close()
        
        return cursor.lastrowid

    def update_party(self, party_id, name, description, start_date, end_date):
        connection = None
        cursor = None
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()
            
            query = """
                UPDATE partidos 
                SET nombre = %s, descripcion = %s, 
                    fecha_inicio = %s, fecha_fin = %s
                WHERE id = %s
            """
            cursor.execute(query, (name, description, start_date, end_date, party_id))
            connection.commit()
            
            return True
        except Exception as e:
            print(f"Error updating party: {e}")
            return False
        finally:
            if cursor:
                cursor.close()
            if connection and connection.is_connected():
                connection.close()

    def delete_party(self, party_id):
        connection = None
        cursor = None
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()
            
            query = "DELETE FROM partidos WHERE id = %s"
            cursor.execute(query, (party_id,))
            connection.commit()
            
            return True
        except Exception as e:
            print(f"Error deleting party: {e}")
            return False
        finally:
            if cursor:
                cursor.close()
            if connection and connection.is_connected():
                connection.close()