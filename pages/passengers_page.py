from selenium.webdriver.common.by import By
from .base_page import BasePage
import allure
from faker import Faker

fake = Faker()

class PassengersPage(BasePage):
    """Page Object para ingresar la informacion de los usuarios"""
    
    #Localizadores
    FIRST_NAME_INPUT = (By.ID, "passenger_0_firstName")
    LAST_NAME_INPUT = (By.ID, "passenger_0_lastName")
    EMAIL_INPUT = (By.ID, "contact_email")
    PHONE_INPUT = (By.ID, "contact_phone")
    CONTINUE_BUTTON = (By.ID, "continue_to_services")

    @allure.step("Ingresar informacion de los pasajeros Fake")
    def enter_passenger_info(self):
        """Rellena los campos de informacion del usuario """
        
        #Simular el llenado de informacion del usuario
        self._type(*self.FIRST_NAME_INPUT, fake.first_name())
        self._type(*self.LAST_NAME_INPUT, fake.last_name())
        self._type(*self.EMAIL_INPUT, fake.email())
        self._type(*self.PHONE_INPUT, fake.phone_number[:10])#Longitud del telefono en Colombia
        
        #Simulacion del Scroll
        allure.attach("Informacion de pasajeros con datos falsos", name="Datos pasajeros",attachment_type = allure.attachment_type)
        self.click(*self.CONTINUE_BUTTON)
    

        
    