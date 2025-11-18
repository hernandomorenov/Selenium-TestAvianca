from selenium.webdriver.common.by import By
from utils.logger import logger
from .base_page import BasePage
import allure
from faker import Faker

fake = Faker()

class PaymentsPage(BasePage):
    """Page Object para el formulario de pagos"""
    #Localizadores
    CARD_NUMBER_INPUT = (By.ID, "card_number")
    EXPERY_DATE_INPUT = (By.ID, "expiry_date")
    CVV_INPUT = (By.ID, "cvv")
    CARD_HOLDER_NAME_INPUT = (By.ID, "card_holder_name")
    PAY_BUTTON = (By.ID, "submit_payment")
    REJECTION_MESSAGE = (By.ID, "payment_rejection_message") #Asumiendo un  localizador para el resultado
    
    @allure.step("Realizar pago con tarjeta fake")
    def pay_with_fake_card(self):
        """Llena la informacion de pago con datos fake y envía el formulario"""
        
        #Generar los datos falsos. 
        card_number = fake.credit_card_number()
        expiry_date = "12/26" #simulación
        cvv = fake.numerify('###')
        
        # Ingresar datos
        self._type(*self.CARD_NUMBER_INPUT, card_number)
        self._type(*self.EXPERY_DATE_INPUT, expiry_date)
        self._type(*self.CVV_INPUT, cvv)
        self._type(*self.CARD_HOLDER_NAME_INPUT, fake.name())
        
        logger.info("Información de tajeta fake ingresada")
        
        #Realizar pago (No importa que sea rechazada)
        self._click(*self.PAY_BUTTON)
        logger.info("Botón de pago presionado")
        
    @allure.step("Llenar información de pago, pero no enviarla")
    def fill_payment_info_only(self):
        """Llena el formulario con datos fake pero no presiona el boton de pago. """
        
        card_number = fake.credit_card_number()
        expiry_date = "11/27"
        cvv = fake.numerify('###')

        self._type(*self.CARD_NUMBER_INPUT, card_number)
        self._type(*self.EXPERY_DATE_INPUT, expiry_date)
        self._type(*self.CVV_INPUT, cvv)
        self._type(*self.CARD_HOLDER_NAME_INPUT, fake.name())
        
        logger.info("Formulario de pago llenado, NO enviado")
        allure.attach("Pago no enviado", name="Acción de pago", attachment_type=allure.attachment_type.TEXT)
        
    @allure.step("Validar mensaje de rechazo de pago")
    def validate_payment_rejection(self):
        """Verifica que el mensaje de rechazo (Esperado) aparezca"""
        assert self._is_displayed(*self.REJECTION_MESSAGE),"Fallo: no se encontró el mensaje de rechazo de pago"
        logger.info("Validación exitosa: Mensaje de rechazo de pago encontrado")
        
    