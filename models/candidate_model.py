from config.database import Database

class Candidate:
    def __init__(self):
        self.db = Database()
    
    def get_all_candidates(self):
        """Obtiene todos los candidatos sin información de partido"""
        connection = self.db.get_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = "SELECT * FROM candidatos"
        cursor.execute(query)
        candidates = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return candidates
    
    def get_all_candidates_with_party(self):
        """Obtiene todos los candidatos con información de su partido"""
        connection = self.db.get_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = """
        SELECT c.*, p.nombre as partido_nombre, p.descripcion as partido_descripcion
        FROM candidatos c
        LEFT JOIN partidos p ON c.partido_id = p.id
        """
        cursor.execute(query)
        candidates = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return candidates
    
    def get_candidates_by_party(self, party_id):
        """Obtiene candidatos filtrados por partido"""
        connection = self.db.get_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = "SELECT * FROM candidatos WHERE partido_id = %s"
        cursor.execute(query, (party_id,))
        candidates = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return candidates
    
    def create_candidate(self, name, description, photo, party_id):
        """Crea un nuevo candidato"""
        connection = self.db.get_connection()
        cursor = connection.cursor()
        
        query = """
        INSERT INTO candidatos 
        (nombre, descripcion, foto, partido_id) 
        VALUES (%s, %s, %s, %s)
        """
        cursor.execute(query, (name, description, photo, party_id))
        connection.commit()
        
        last_id = cursor.lastrowid
        
        cursor.close()
        connection.close()
        
        return last_id
    
    def get_candidate_by_id(self, candidate_id):
        """Obtiene un candidato específico por su ID"""
        connection = self.db.get_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = "SELECT * FROM candidatos WHERE id = %s"
        cursor.execute(query, (candidate_id,))
        candidate = cursor.fetchone()
        
        cursor.close()
        connection.close()
        
        return candidate
    
    def update_candidate(self, candidate_id, name, description, photo, party_id):
        """Actualiza la información de un candidato"""
        connection = self.db.get_connection()
        cursor = connection.cursor()
        
        query = """
        UPDATE candidatos 
        SET nombre = %s, descripcion = %s, foto = %s, partido_id = %s
        WHERE id = %s
        """
        cursor.execute(query, (name, description, photo, party_id, candidate_id))
        connection.commit()
        
        affected_rows = cursor.rowcount
        
        cursor.close()
        connection.close()
        
        return affected_rows > 0
    
    def delete_candidate(self, candidate_id):
        """Elimina un candidato y sus votos asociados de manera segura"""
        connection = self.db.get_connection()
        cursor = connection.cursor()
        
        try:
            # 1. Primero eliminamos todos los votos asociados a este candidato
            delete_votes_query = "DELETE FROM votos WHERE candidato_id = %s"
            cursor.execute(delete_votes_query, (candidate_id,))
            votes_deleted = cursor.rowcount
            
            # 2. Luego eliminamos el candidato
            delete_candidate_query = "DELETE FROM candidatos WHERE id = %s"
            cursor.execute(delete_candidate_query, (candidate_id,))
            candidate_deleted = cursor.rowcount
            
            connection.commit()
            
            # Retornamos True si se eliminó el candidato (aunque no tenga votos)
            return candidate_deleted > 0
            
        except Exception as e:
            connection.rollback()
            raise e
        finally:
            cursor.close()
            connection.close()