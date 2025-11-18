import os 
from dotenv import load_dotenv

# Carga las variables del archivo .env
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config', '.env'))

class ConfigManager:
    "Clase para acceder a las variables de configuración del entorno."
    
    @staticmethod
    def get_base_url(env="nuxqa4"):
        "Retorna la URL base según el entorno especificado."
        
        env = env.upper()
        return os.getenv(f"BASE_URL_{env}", "https://nuxqa4.avtest.ink/")
    
    @staticmethod
    def get(key):
        "Retorna la variable de entorno especificada por la clave."
        
        return os.getenv(key)