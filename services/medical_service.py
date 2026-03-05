from database.db_manager import db

class MedicalSearchService:
    @staticmethod
    def search(query: str):
        # Primero, buscar en la base de datos
        return db.search_term_db(query)

medical_service = MedicalSearchService()
