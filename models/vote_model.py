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
        # Traer partido, candidato, votos y foto
        query = """
            SELECT 
                p.id as partido_id,
                p.nombre as partido,
                c.id as candidato_id,
                c.nombre as candidato,
                c.foto as foto,
                COUNT(v.id) as votos
            FROM partidos p
            LEFT JOIN candidatos c ON c.partido_id = p.id
            LEFT JOIN votos v ON v.candidato_id = c.id
            GROUP BY p.id, p.nombre, c.id, c.nombre, c.foto
            ORDER BY p.nombre, votos DESC
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        cursor.close()
        connection.close()
        # Agrupar por partido
        results = {}
        for row in rows:
            partido = row['partido']
            if partido not in results:
                results[partido] = {'partido': partido, 'candidates': [], 'total_votes': 0}
            candidate = {
                'id': row['candidato_id'],
                'nombre': row['candidato'],
                'foto': row['foto'],
                'votos': row['votos']
            }
            if row['candidato_id'] is not None:
                results[partido]['candidates'].append(candidate)
                results[partido]['total_votes'] += row['votos']
        # Convertir a lista
        return list(results.values())