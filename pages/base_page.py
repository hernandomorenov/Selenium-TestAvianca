import allure
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from utils.logger import logger

class BasePage:
    
    def __init__(self, driver: WebDriver, base_url: str):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(self.driver,20) # Tiempo de espera explicito por defecto
        
    @allure.step("Navegando a la url: {url}")
    def navigate(self, url=""):
        """Navega a la URL base o a una sub-URL."""
        full_url = self.base_url + url
        logger.info(f"Navegando a: {full_url}")
        self.driver.get(full_url)
        self.driver.maximize_window()
        
    @allure.step("Esperar elemento: {by} - {value}")
    def _wait_for_element(self, by, value):
        """Espera hasta que el elemento sea visible en la pagina."""
        try:
            element = self.wait.until(EC.visibility_of_element_located((by, value)))
            return element
        except TimeoutException:
            logger.error(f"Elemento no encontrado: {by} - {value}")
            #Proporciona un paso de Allure en caso de fallo
            raise NoSuchElementException(f"Elemento no encontrado despues de esperar {self.wait._timeout} segundos: {by} - {value}")
     
    # Metodo para hacer click en un elemento   
    @allure.step("Hacer click en el elemnto: {by} -{value}")
    def _click(self, by, value):
        """Hace click en el elemento especificado"""
        element = self.wait.until(EC.element_to_be_clickable((by, value)))
        element.click()
        logger.info(f"Click en el elemento: {by} - {value}")
        
    #Metodo para hacer click haciendo uso de Js
    #    
    @allure.step("Hacer click en el elemento usando JavaScript: {by} -{value}")
    def _js_click(self, by, value):
        """Fuerza un click en el elemento usando JavaScript, útil para elementos oscurecidos/no interactuables."""
        element = self.wait.until(EC.presence_of_element_located((by, value))) # Usamos presence, no clickeable
        self.driver.execute_script("arguments[0].click();", element)
        logger.info(f"Click forzado con JS en el elemento: {by} - {value}")
    
    # Metodo para escribir en un elemento
    @allure.step("Escribir en el elemento: {by}='{value}'")
    def _type(self, by, value, text: str):
        """Escribe el texto en el elemento especificado."""
        element = self._wait_for_element(by, value)
        element.clear()
        element.send_keys(text)
        logger.info(f"Texto '{text}' ingresando en el elemento: {by}='{value}'")
        
    # Metodo para obtener texto de un elemento
    @allure.step("Obtener texto del elemento: {by}='{value}'")
    def _get_text(self, by, value):
        """Obtiene el texto del elemento especificado."""
        element = self._wait_for_element(by, value)
        return element.text
    
    #Verifica si un elemento se encuentra visible en la página
    @allure.step("Verificar si el elemento esta visible: {by}='{value}'")
    def _is_displayed(self, by, value):
        """Verifica si el elemento se encuentra visible"""
        try:
            return self.wait.until(EC.visibility_of_element_located((by, value))).is_displayed()
        except TimeoutException:
            return False
        
    @allure.step("Validar URL actual")
    def _validate_url(self, expected_url_part: str):
        """Valida si la URL actual contiene una subcadena esperada"""
        current_url = self.driver.current_url
        logger.info(f"Validando URL: '{current_url}' vs esperado: '{expected_url_part}'")
        assert expected_url_part in current_url, \
            f"Fallo de asersión: la URL esperada '{expected_url_part}' no esta en la URL actual '{current_url}'."
        allure.attach(current_url, name="URL Actual", attachment_type=allure.attachment_type.TEXT)