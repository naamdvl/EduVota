from config.database import Database
from datetime import datetime

class Party:
    def __init__(self):
        self.db = Database()
    
    def get_all_parties(self):
        """Todos los partidos ordenados por fecha de inicio"""
        connection = self.db.get_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = "SELECT * FROM partidos ORDER BY fecha_inicio DESC"
        cursor.execute(query)
        parties = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return parties
    
    def get_active_parties(self):
        """Partidos activos con su información básica"""
        connection = None
        cursor = None
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor(dictionary=True)
            
            current_datetime = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            query = """
                SELECT id, nombre, descripcion, fecha_inicio, fecha_fin 
                FROM partidos
                WHERE fecha_inicio <= %s AND fecha_fin >= %s
                ORDER BY fecha_inicio DESC
            """
            cursor.execute(query, (current_datetime, current_datetime))
            parties = cursor.fetchall()
            

            for party in parties:
                if isinstance(party['fecha_inicio'], str):
                    party['fecha_inicio'] = datetime.strptime(party['fecha_inicio'], '%Y-%m-%d %H:%M:%S')
                if isinstance(party['fecha_fin'], str):
                    party['fecha_fin'] = datetime.strptime(party['fecha_fin'], '%Y-%m-%d %H:%M:%S')
            
            return parties
            
        except Exception as e:
            print(f"Error en get_active_parties: {str(e)}")
            return []
        finally:
            if cursor:
                cursor.close()
            if connection and connection.is_connected():
                connection.close()
    
    def get_party_by_id(self, party_id):
        """Partidos específico por su ID"""
        connection = self.db.get_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = "SELECT * FROM partidos WHERE id = %s"
        cursor.execute(query, (party_id,))
        party = cursor.fetchone()
        # Normalizar tipos: convertir cadenas a datetime si es necesario
        try:
            if party:
                if isinstance(party.get('fecha_inicio'), str):
                    party['fecha_inicio'] = datetime.strptime(party['fecha_inicio'], '%Y-%m-%d %H:%M:%S')
                if isinstance(party.get('fecha_fin'), str):
                    party['fecha_fin'] = datetime.strptime(party['fecha_fin'], '%Y-%m-%d %H:%M:%S')
        except Exception as e:
            # Si el parse falla, imprimimos para depuración y devolvemos el registro tal cual
            print(f"Warning: no se pudo parsear fechas en get_party_by_id: {e}")

        cursor.close()
        connection.close()

        return party
    
    def create_party(self, name, description, start_date, end_date):
        """Crea un nuevo partido"""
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
        """Actualiza la información de un partido"""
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
            
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Error updating party: {str(e)}")
            return False
        finally:
            if cursor:
                cursor.close()
            if connection and connection.is_connected():
                connection.close()

    def delete_party(self, party_id):
        """Elimina un partido y sus candidatos asociados"""
        connection = None
        cursor = None
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()
            
            # Primero eliminar candidatos asociados
            delete_candidates = "DELETE FROM candidatos WHERE partido_id = %s"
            cursor.execute(delete_candidates, (party_id,))
            
            # Luego eliminar el partido
            delete_party = "DELETE FROM partidos WHERE id = %s"
            cursor.execute(delete_party, (party_id,))
            
            connection.commit()
            return cursor.rowcount > 0
            
        except Exception as e:
            if connection:
                connection.rollback()
            print(f"Error deleting party: {str(e)}")
            raise e
        finally:
            if cursor:
                cursor.close()
            if connection and connection.is_connected():
                connection.close()