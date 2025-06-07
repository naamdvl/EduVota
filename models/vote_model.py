from config.database import Database

class Vote:
    def __init__(self):
        self.db = Database()
    
    def register_vote(self, user_id, candidate_id, party_id):
        connection = self.db.get_connection()
        cursor = connection.cursor()
        
        query = """
            INSERT INTO votos (usuario_id, candidato_id, partido_id)
            VALUES (%s, %s, %s)
        """
        cursor.execute(query, (user_id, candidate_id, party_id))
        connection.commit()
        
        cursor.close()
        connection.close()
        
        return cursor.lastrowid
    
    def has_user_voted(self, user_id, party_id):
        connection = self.db.get_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = """
            SELECT id FROM votos 
            WHERE usuario_id = %s AND partido_id = %s
        """
        cursor.execute(query, (user_id, party_id))
        vote = cursor.fetchone()
        
        cursor.close()
        connection.close()
        
        return vote is not None
    
    def get_voting_results(self):
        connection = self.db.get_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = """
            SELECT 
                p.nombre as partido,
                c.nombre as candidato,
                COUNT(v.id) as votos
            FROM votos v
            JOIN candidatos c ON v.candidato_id = c.id
            JOIN partidos p ON v.partido_id = p.id
            GROUP BY p.nombre, c.nombre
            ORDER BY p.nombre, votos DESC
        """
        cursor.execute(query)
        results = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return results