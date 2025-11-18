import os
import logging
import sys
from .config_manager import ConfigManager

LOG_FILE = ConfigManager.get("LOG_FILE")

def setup_logger():
    """configura el logger centralizado en un archivo."""
    
    if not os.path.exists('logs'):
        os.makedirs('logs')
        
    logger = logging.getLogger("Automatizationlogger")
    logger.setLevel(logging.INFO)
    
    #Evita agregar múltiples handlers en ejecuciones paralelas o repetidas
    if not logger.hasHandlers():
        #Handler para el archivo de log
        file_handler = logging.FileHandler(
            os.path.join('logs', LOG_FILE), 
            mode="w", 
            encoding="utf-8")
        file_handler.setLevel(logging.INFO)
        
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)

        
    # Formato del log
    formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(name)s - (%(filename)s:%(lineno)d) -%(message)s', datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    
    #Agregrar los handlers al logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

logger = setup_logger()
    
    
        
    