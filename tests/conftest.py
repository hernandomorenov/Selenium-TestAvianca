import pytest
import allure
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
import time
import os

from utils.config_manager import ConfigManager
from utils.logger import logger
from utils.db_manager import DBManager

def pytest_addoption(parser):
    """Define las opciones de linea de comandos para pytest."""
    parser.addoption(
        "--browser",
        action="store",
        default="chrome",
        help="Tipo de navegador: chrome, firefox, edge")
    parser.addoption(
        "--env",
        action="store",
        default="nuxqa4",
        help="Entorno de prueba: nuxqa4, nuxqa5"
    )

@pytest.fixture(scope="session")
def base_url(request):
    """Fixture para seleccionar la URL base según el parametro --env"""
    env = request.config.getoption("--env")
    url = ConfigManager.get_base_url(env)
    logger.info(f"Usando la url base: {url} en el entorno: {env}")
    return url

@pytest.fixture(scope="session")
def environment_name(request):
    """Fixture para obtener el nombre del entorno de prueba."""
    return request.config.getoption("--env")

@pytest.fixture(scope="function")
def driver(request):
    """Fixture para inicializar el webdriver (setup) y cerrarlo (teardown) soporta multiples navegadores """
    
    browser_name = request.config.getoption("--browser").lower()
    
    logger.info(f"Iniciando el navegador: {browser_name} ")
    
    if browser_name == "chrome":
        options = ChromeOptions()
        options.add_argument("--start-maximized")
        _driver = webdriver.Chrome(options=options)
    elif browser_name == "firefox":
        options = FirefoxOptions()
        options.add_argument("--start-maximized")
        _driver = webdriver.Firefox(options=options)
    elif browser_name == "edge":
        options = EdgeOptions()
        options.add_argument("--start-maximized")
        _driver = webdriver.Edge(options=options)
    else: 
        raise ValueError(f"Navegador no soportado: {browser_name}")
    
    #Uso de yield para el teardown despus de la prueba
    yield _driver
    
    # --- teardown (Manejo de fallos y ccierre) ---
    test_failed = any(
        getattr(request.node, f"rep_{when}", None) and getattr(request.node, f"rep_{when}").failed
        for when in ("setup", "call", "teardown")
    )
    if test_failed: # Si hay un fallo en cualquier fase
        # Adjunta una captura de pantalla al reporte de allure
        allure.attach(
            _driver.get_screenshot_as_png(),
            name="screenshot_on_failure",
            attachment_type=allure.attachment_type.PNG
        )
        logger.error(f"screenshot tomada por el fallo: {request.node.name}")
        
    logger.info("Cerrando el navegador.")
    _driver.quit()
    
    @pytest.hookimpl(hookwrapper=True, tryfirst=True)
    def pytest_runtest_makereport(item,call):
        """Hook para obtener el resultado de la prueba."""
        outcome = yield
        rep = outcome.get_result()
        
        #Adjunta el objeto report a el item para acceso en los fixtures
        setattr(item, "rep_" + rep.when, rep)
        
        if rep.when == "call":
            
            #Ejecución del test después del "call"
            
            # 1. Registro en la base de datos
        
            db_manager = DBManager()
            
            status = "PASS" if rep.passed else "FAIL"
            
            #Obtener el entorno  Necesario para el registro en la base de datos
            try: 
                environment = item.funcargs['enviroment_name']
            except KeyError:
                environment = "N/A" #En caso de que Fixture no este disponile
                
            db_manager.insert_result(
                test_id = item.nodeid,
                test_name = item.name,
                status=status,
                duration=rep.duration,
                environment=environment
            )
            db_manager.close()

            # 2. logging
            logger.info(f'Resultado: {item.name} | Estado: {status} | Duración: {rep.duration:.2f}s')
            
            # 3. Allure Status
            if rep.failed:
                allure.dynamic.status = allure.status.Status.FAILED
            elif rep.skipped:
                allure.dynamic.status = allure.status.Status.SKIPPED
            else: 
                allure.dynamic.status = allure.status.Status.PASSED   
    