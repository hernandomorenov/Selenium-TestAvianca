import sqlalchemy as sa
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base
from .config_manager import ConfigManager
from .logger import logger

DB_URL = f"sqlite:///{ConfigManager.get('DB_NAME')}"
Base = declarative_base()

class TestResult(Base): 
    """Modelo de datos para almacenar los resultados de las pruebas."""
    __tablename__ = 'execution_results'
    
    id = sa.Column(sa.Integer, primary_key=True)
    test_id = sa.Column(sa.String, nullable=False)
    test_name = sa.Column(sa.String, nullable=False)
    status = sa.Column(sa.String, nullable=False)
    duration = sa.Column (sa.Float)
    timestamp = sa.Column(sa.DateTime, default=sa.func.now())
    environment = sa.Column(sa.String)

class DBManager:
    """Clase para gestionar la base de datos de resultados de pruebas."""
    
    def __init__(self):
        self.engine = sa.create_engine(DB_URL)
        Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
        logger.info(f"Base de datos inicializada correctamente.{DB_URL}")
        
    def insert_result(self, test_id:str, test_name:str, status:str, duration:float, environment:str):
        """Inserta un nuevo resultado de la prueba en la base de datos."""
        try:
            new_result = TestResult(
                test_id=test_id,
                test_name=test_name,
                status=status,
                duration=duration,
                environment= environment
            )
            self.session.add(new_result)
            self.session.commit()
            logger.info(f"Resultado insertado: {test_id} - {status}")
        except Exception as e:
            logger.error(f"Error al insertar el resultado: {e}")
            self.session.rollback()
            
    def close(self):
        """Cierra la sesion de la base de datos. """
        self.session.close()
        
        