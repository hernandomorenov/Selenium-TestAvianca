from selenium.webdriver.common.by import By
from .base_page import BasePage
import allure
from utils.logger import logger

class ServicesPage(BasePage):
    """Page objects para la seleccion de los servicios adicionales"""
    
    #Localizadores
    LOUNGE_SERVICE_CHECKBOX = (By.ID, "Service_avianca_lounges")
    ANY_SERVICE_CHECKBOX = (By.XPATH, "(//input[@type='checkbox'])[1]")
    CONTINUE_BUTTON = (By.ID,"continue-to-seatmap")
    
    @allure.step("Seleccionar servicio lounge o alternativo")
    def select_lounge_or_any(self):
        #Selecciona Avianca lounges, si no esta disponible, selecciona otro servicio
        try:
            # 1. Intenta seleccionar Avianca lounges
            self._click(*self.LOUNGE_SERVICE_CHECKBOX)
            logger.info("Avianca lounges seleccionado.")
            allure.attach("Avianca lounges", name="Servicio Seleccionado", attachment_type=allure.attachment_type.TEXT)
        except Exception as e:
            logger.warning(f"Avianca lounges no disponible o error al seleccionar, intentando seleccionar otro servicio, Error {e}")
            
            # 2. Si falla, seleccionar el cualquier otro servicio
            try:
                self._click(*self.ANY_SERVICE_CHECKBOX)
                logger.info("Servicio alternativo seleccionado")
                allure.attach("Alternativo(Primero disponible),", name="Servicio seleccionado", attachment_type=allure.attachment_type.TEXT)
                
                self._click(*self.CONTINUE_BUTTON)
            except Exception as e_alt:
                logger.error(f"No se pudo seleccionar ningun servicio, error alternativo: {e_alt}")
                allure.attach("Ningún servicio seleccionado o disponible", name="Servicio seleccionado", attachment_type=allure.attachment_type.TEXT)
                
            self._click(*self.CONTINUE_BUTTON)
            
    @allure.step("No seleccionar ningún servicio y continuar")
    def skip_services(self):
        """Continua a la siguiente página sin seleccionar servicios """
        logger.info("Omitiendo selección de servicios")
        self._click(*self.CONTINUE_BUTTON)