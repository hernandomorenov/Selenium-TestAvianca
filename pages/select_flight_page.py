from selenium.webdriver.common.by import By
from .base_page import BasePage
import allure

class SelectFlightPage(BasePage):
    """Page Obkect para la seleccion de vuelos"""
    
    #Localizadores, 
    BASIC_FARE_BUTTON = (By.XPATH, "//button[contains(text(), 'Basic)]")
    FLEX_FARE_BUTTON = (By.XPATH, "//button[contains(text(), 'Flex')]")
    CONTINUE_BUTTON = (By.XPATH, "continue-to-passangers")#Asumiendo un ID
    
    #Mensajes de vuelo selecciondo (ParaRound trip)
    
    FLIGHT_SEGMENT_TITLE = (By.XPATH, "h2[contains(text(), 'Segmento de vuelo:')]")
    
    @allure.step("Seleccionar tarifa: {fare_type}")
    def select_fare(self, fare_type: str):
        """Selecciona una tarifa (Basic, Flex, etc.)"""
        fare_type = fare_type.lower()
        locator = None
        
        if fare_type == 'basic':
            locator = self.BASIC_FARE_BUTTON
        elif fare_type == 'flex':
            locator = self.FLEX_FARE_BUTTON
            
        if locator:
            self._click(*locator)
            allure.attach(fare_type, name="Tarifa Seleccionada", attachment_type=allure.attachment_type.TEXT)
            self.driver.execute_script("window.scrollBy(0, 500);") #Scroll para asegurar la visibilidad
            self._click(*self.CONTINUE_BUTTON)
            
    @allure.step("Continuar al siguiente paso (Pasjeros) ")
    def continue_to_passengers(self):
        """Hacer click en el boton continuar"""
        self._click(*self.CONTINUE_BUTTON)