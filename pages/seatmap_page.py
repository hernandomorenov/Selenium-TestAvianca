from selenium.webdriver.common.by import By
from .base_page import BasePage
import allure
from utils.logger import logger

class SeatmapPage(BasePage):
    """Página para la seleccion de asientos"""
    
    #Localizadoresde tipos de asientos
    SEAT_ECONOMY = (By.XPATH, "//div[contains(@class, 'economi-seat') and not (@class, 'univailable')]")
    SEAT_PLUS = (By.XPATH, "//div[contains(@class, 'plus-seat') and not (@class, 'univailable)]")
    SEAT_PREMIUM = (By.XPATH, "//div[contains(@class, 'premium-seat') and not (@class, 'univailable')]")
    CONTINUE_BUTTON = (By.XPATH, 'continue-to-payments')
    
    @allure.step("Seleccionar asiento de tipo Economy")
    def select_economy_seat(self):
        """Busca y selecciona el primer asiendo Economy disponible"""
        #Se asume que el licalizador apunta a asiendos disponinbles (not(@class, 'unavailable'))
        self._click(*self.SEAT_ECONOMY)
        logger.info("Asiendo Economy seleccionado.")
        allure.attach("Economy", name="Tipo de asiento", attachment_type=allure.attachment_type.TEXT)
        
    def select_mixed_seats(self):
        """Intenta selecciona multiples tipos de asiento (Plus, Economy, Premium)"""
        select_types = []
        seats_to_try = [
            ("Plus", self.SEAT_PLUS),
            ("Economy", self.SEAT_ECONOMY),
            ("Premium", self.SEAT_PREMIUM),
            ("Economy 2", self.SEAT_ECONOMY)#Un segundo Economy si hay mas pasjeros
        ]
        for name, locator in seats_to_try:
            try:
                #Encuentra el elemento y hace click (Puede fallar si no hay disponibles)
                self._click(*locator)
                select_types.append(name)
                logger.info(f"Asiento {name} seleccionado con éxito")
            except Exception:
                logger.warning(f"Asiento de tipo {name} no disponisble. Saltando")
                
        allure.attach(str(select_types), name="Asientos Mixtos seleccionados", attachment_type=allure.attachment_type.TEXT)
        self._click(*self.CONTINUE_BUTTON)