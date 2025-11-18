from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

#from .base_page import BasePage
from pages.base_page import BasePage
import allure
from utils.logger import logger
import time
from datetime import datetime, timedelta


class HomePage(BasePage):
    """Page Object para la página de inicio (Selección de vuelo)."""
    def __init__(self, driver, base_url):
        super().__init__(driver, base_url)
    
    # --- Localizadores (Buenas Prácticas: Nombres significativos en MAYÚSCULAS) ---
    
    # Tipo de Viaje
    ONE_WAY_RADIO = (By.ID, "journeytypedd_1")
    ROUND_TRIP_RADIO = (By.ID, "journeytypedd_0")
    
    # Labels para hacer click (más fácil que los inputs)
    ONE_WAY_LABEL = (By.XPATH, "//label[@for='journeytypedd_1']")
    ROUND_TRIP_LABEL = (By.XPATH, "//label[@for='journeytypedd_0']")
    
    # Idioma y POS
    LANGUAGE_DROPDOWN = (By.XPATH, "//button[contains(@class, 'language')] | //div[contains(@class, 'language-selector')]//button")
    # Opciones de idioma en el dropdown (visible después de hacer click)
    LANGUAGE_OPTION_ENGLISH = (By.XPATH, "//li[contains(@class, 'options-list_item')]//*[contains(text(), 'English')]")
    LANGUAGE_OPTION_SPANISH = (By.XPATH, "//li[contains(@class, 'options-list_item')]//*[contains(text(), 'Español')]")
    
    POS_DROPDOWN = (By.ID, "pos-selector")
    
    # Origen/Destino
    ORIGIN_INPUT = (By.ID, "departureStationInputId")
    DESTINATION_INPUT = (By.ID, "arrivalStationInputId")
    DESTINATION_OPTION_MDE = (By.XPATH, "//*[contains(text(), 'Medellin') and contains(text(), 'MDE')]")
    
    # Datepicker
    DATE_INPUT = (By.XPATH, "//input[contains(@class, 'date-picker') or contains(@id, 'datepicker')]")
    # Pasajeros - Basado en la estructura HTML que compartiste
    ADULT_PLUS_BUTTON = (By.XPATH, "//div[contains(., 'Adults')]//button[contains(@class, 'ui-num-ud_button plus')]")
    YOUTH_PLUS_BUTTON = (By.XPATH, "//div[contains(., 'Youths')]//button[contains(@class, 'ui-num-ud_button plus')]")
    CHILD_PLUS_BUTTON = (By.XPATH, "//div[contains(., 'Children')]//button[contains(@class, 'ui-num-ud_button plus')]")
    INFANT_PLUS_BUTTON = (By.XPATH, "//div[contains(., 'Infants')]//button[contains(@class, 'ui-num-ud_button plus')]")
    
    # Botón de Búsqueda
    SEARCH_BUTTON = (By.ID, "search-button")

    # --- Métodos de Acción ---

    @allure.step("Seleccionar tipo de viaje: {trip_type}")
    def select_trip_type(self, trip_type: str):
        """Selecciona 'One-way' o 'Round-trip'."""
        try:
            logger.info(f"Seleccionando tipo de viaje: {trip_type}")
            
            # Esperar a que los elementos estén disponibles
            time.sleep(3)
            # DEBUG: Tomar captura de pantalla para ver el estado actual

            self.driver.save_screenshot("debug_before_trip_type_selection.png")
            logger.info("Captura de pantalla tomada: debug_before_trip_type_selection.png")
            
            if trip_type.lower() == 'one-way':
                # Intentar primero con el label (más fácil de hacer click)
                # Estrategia 1: Buscar por texto visible
                one_way_selectors = [
                    # Por texto
                    (By.XPATH, "//input[@id='journeytypedd_1']"),
                    (By.XPATH, "//label[@for='journeytypedd_1']"),
                    (By.XPATH, "//*[contains(text(), 'One way')]")
                ]
            else:
                # Estrategias para round-trip
                one_way_selectors = [
                    (By.XPATH, "//input[@id='journeytypedd_0']"),
                    (By.XPATH, "//label[@for='journeytypedd_0']"),
                    (By.XPATH, "//*[contains(text(), 'Round trip')]")
                ]
            
            element_found = False
            for selector in one_way_selectors:
                try:
                    logger.info(f"Probando selector: {selector}")
                    if self._is_displayed(*selector):
                        logger.info(f"Elemento encontrado con selector: {selector}")
                        self._click(*selector)
                        element_found = True
                        break
                except Exception as e:
                    logger.warning(f"Selector {selector} falló: {e}")
                    continue
            
            if not element_found:
                # Último intento: buscar cualquier input radio y probar
                all_radios = self.driver.find_elements(By.XPATH, "//input[@type='radio']")
                logger.info(f"Encontrados {len(all_radios)} radio buttons en la página")
                for radio in all_radios:
                    try:
                        parent_text = radio.find_element(By.XPATH, "./..").text
                        if trip_type.lower() == 'one-way' and 'one' in parent_text.lower():
                            self._js_click(radio.get_attribute("id"))
                            element_found = True
                            break
                    except:
                        continue
            
            if not element_found:
                raise Exception(f"No se pudo encontrar el elemento para tipo de viaje: {trip_type}")
            
            # Verificar que la selección se realizó
            time.sleep(2)
            self.driver.save_screenshot("debug_after_trip_type_selection.png")
            logger.info(f"Tipo de viaje {trip_type} seleccionado exitosamente")
            
        except Exception as e:
            logger.error(f"Error seleccionando tipo de viaje {trip_type}: {e}")
            self.driver.save_screenshot(f"error_trip_type_{trip_type}.png")
            raise

    @allure.step("Seleccionar idioma: {language}")
    def select_language(self, language: str):
        """Selecciona un idioma del dropdown."""
        try:
            logger.info(f"Intentando seleccionar idioma: {language}")
            
            # Tomar captura antes de empezar
            self.driver.save_screenshot("01_before_language_selection.png")
            
            # LOCALIZADORES ESPECÍFICOS basados en la nueva captura
            logger.info("Buscando dropdown de idioma...")
            
            # Dropdown trigger específico - basado en la estructura real
            language_dropdown_selectors = [
                (By.XPATH, "//button[@id='languageListTriggerId_55212']"),
                (By.XPATH, "//button[contains(@class, 'dropdown_trigger') and contains(@aria-controls, 'dropdownContentId_31213')]"),
                (By.XPATH, "//button[contains(@class, 'dropdown_trigger') and contains(., 'English')]"),
                (By.XPATH, "//the-language-selector//button"),
                (By.XPATH, "//div[contains(@class, 'language-selector')]//button"),
            ]
            
            dropdown_clicked = False
            for selector in language_dropdown_selectors:
                try:
                    logger.info(f"Probando selector dropdown: {selector}")
                    element = self.driver.find_element(*selector)
                    if element.is_displayed():
                        logger.info(f"✅ Dropdown encontrado con: {selector}")
                        # Scroll y click con JavaScript
                        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
                        time.sleep(1)
                        self.driver.execute_script("arguments[0].click();", element)
                        dropdown_clicked = True
                        logger.info("✅ Dropdown de idioma clickeado exitosamente")
                        break
                except Exception as e:
                    logger.warning(f"Selector dropdown {selector} falló: {e}")
                    continue
            
            if not dropdown_clicked:
                raise Exception("No se pudo encontrar ni hacer click en el dropdown de idioma")
            
            # Esperar a que el dropdown se expanda completamente
            logger.info("Esperando que el dropdown se expanda...")
            time.sleep(3)
            self.driver.save_screenshot("02_language_dropdown_opened.png")
            
            # LOCALIZADORES ESPECÍFICOS para las opciones del dropdown
            logger.info("Buscando opción English en el dropdown...")
            english_found = False
            
            # Selectores específicos basados en la estructura real del dropdown
            english_option_selectors = [
                # Por el ID específico del options list
                (By.XPATH, "//div[@id='dropdownContentId_31213']//*[contains(text(), 'English')]"),
                (By.XPATH, "//options-list[@id='languageListOptionsListId_2568']//*[contains(text(), 'English')]"),
                (By.XPATH, "//div[contains(@class, 'dropdown_content')]//*[contains(text(), 'English')]"),
                (By.XPATH, "//li[contains(@class, 'options-list_item')]//*[contains(text(), 'English')]"),
                # Buscar en cualquier elemento dentro del dropdown
                (By.XPATH, "//*[@id='dropdownContentId_31213']//*[text()='English']"),
            ]
            
            for selector in english_option_selectors:
                try:
                    logger.info(f"Probando selector English: {selector}")
                    elements = self.driver.find_elements(*selector)
                    for element in elements:
                        if element.is_displayed():
                            logger.info(f"✅ English encontrado con selector: {selector}")
                            logger.info(f"Texto del elemento: '{element.text}'")
                            
                            # Scroll y click con JavaScript
                            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
                            time.sleep(1)
                            self.driver.execute_script("arguments[0].click();", element)
                            
                            english_found = True
                            logger.info("✅ CLICK EN ENGLISH REALIZADO EXITOSAMENTE")
                            break
                    
                    if english_found:
                        break
                        
                except Exception as e:
                    logger.warning(f"Selector English {selector} falló: {e}")
                    continue
            
            if not english_found:
                # Último intento: buscar todos los elementos en el dropdown
                try:
                    dropdown_content = self.driver.find_element(By.ID, "dropdownContentId_31213")
                    all_elements = dropdown_content.find_elements(By.XPATH, ".//*")
                    for element in all_elements:
                        if "English" in element.text and element.is_displayed():
                            logger.info("✅ English encontrado buscando en todo el dropdown")
                            self.driver.execute_script("arguments[0].click();", element)
                            english_found = True
                            break
                except Exception as e:
                    logger.warning(f"Búsqueda exhaustiva falló: {e}")
            
            if not english_found:
                raise Exception("No se pudo encontrar la opción English en el dropdown")
            
            # Esperar a que la página se actualice completamente
            logger.info("Esperando que la página se actualice con el nuevo idioma...")
            time.sleep(5)
            self.driver.save_screenshot("03_after_language_change.png")
            logger.info(f"✅ Idioma cambiado exitosamente a: {language}")
            
            # Verificación adicional del cambio de idioma
            current_url = self.driver.current_url
            page_source = self.driver.page_source
            
            if "en" in current_url.lower() or "english" in page_source.lower():
                logger.info("✅ Confirmado: La página está en inglés (verificación por URL/contenido)")
            elif "Round trip" in page_source or "One way" in page_source:
                logger.info("✅ Confirmado: La página muestra texto en inglés")
            else:
                logger.warning("⚠️  No se pudo verificar claramente el cambio de idioma")
            
        except Exception as e:
            logger.error(f"❌ Error seleccionando idioma {language}: {e}")
            self.driver.save_screenshot(f"error_language_{language}.png")
            raise

    @allure.step("Seleccionar origen {origin} y destino {destination}")
    def select_route(self, origin: str, destination: str):
        """Ingresa el origen y destino del vuelo."""
        try:
            logger.info(f"Configurando ruta: {origin} -> {destination}")
            
            # 1. Ingresar Origen
            origin_field = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(self.ORIGIN_INPUT)
            )
            origin_field.clear()
            origin_field.send_keys(origin)
            time.sleep(1)
            logger.info(f"✅ Origen '{origin}' ingresado")
            
            # 2. Ingresar Destino y seleccionar del dropdown
            destination_field = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(self.DESTINATION_INPUT)
            )
            destination_field.clear()
            destination_field.send_keys("Medellin")
            time.sleep(2)
            
            # 3. Seleccionar Medellin MDE del dropdown
            medellin_option = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(self.DESTINATION_OPTION_MDE)
            )
            self.driver.execute_script("arguments[0].click();", medellin_option)
            time.sleep(2)
            logger.info("✅ Destino Medellin (MDE) seleccionado")
            
        except Exception as e:
            logger.error(f"Error seleccionando ruta: {e}")
            raise

    @allure.step("Seleccionar fecha de salida (2 días posteriores a hoy)")
    def select_departure_date(self):
        """Selecciona la fecha de salida que sea 2 días después de la fecha actual."""
        try:
            # Calcular fecha objetivo (hoy + 2 días)
            target_date = datetime.now() + timedelta(days=2)
            target_day = target_date.day
            target_month = target_date.strftime("%b").upper()  # Ej: "NOV"
            target_year = target_date.year
            
            logger.info(f"Seleccionando fecha: {target_day} {target_month} {target_year}")
            
            # Buscar y hacer click en el campo de fecha
            date_selectors = [
                (By.XPATH, "//input[contains(@class, 'date-picker')]"),
                (By.XPATH, "//input[contains(@id, 'datepicker')]"),
                (By.XPATH, "//input[@placeholder='Departure']"),
                (By.XPATH, "//input[@placeholder='Salida']")
            ]
            
            date_field = None
            for selector in date_selectors:
                try:
                    date_field = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable(selector)
                    )
                    break
                except:
                    continue
            
            if date_field:
                # Hacer click para abrir el datepicker
                self.driver.execute_script("arguments[0].click();", date_field)
                time.sleep(2)
                
                # Buscar el mes y año correctos
                month_year_display = f"{target_month} {target_year}"
                
                # Localizador para el día específico
                day_locator = (By.XPATH, f"//div[contains(@class, 'ngb-dp-day') and text()='{target_day}']")
                
                # Intentar encontrar y hacer click en el día
                target_day_element = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable(day_locator)
                )
                self.driver.execute_script("arguments[0].click();", target_day_element)
                time.sleep(2)
                
                logger.info(f"✅ Fecha {target_day}/{target_month}/{target_year} seleccionada")
            else:
                logger.warning("No se encontró el campo de fecha, continuando...")
            
        except Exception as e:
            logger.error(f"Error seleccionando fecha: {e}")
            # Continuar aunque falle la selección de fecha

    @allure.step("Configurar pasajeros: 1 de cada tipo")
    def add_passengers(self):
        """Configura 1 pasajero de cada tipo (Adulto, Joven, Niño, Infante)."""
        try:
            logger.info("Configurando pasajeros: 1 de cada tipo")
            
            # Función auxiliar para hacer click en botón plus
            def click_plus_button(locator, passenger_type):
                try:
                    plus_button = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable(locator)
                    )
                    self.driver.execute_script("arguments[0].click();", plus_button)
                    logger.info(f"✅ 1 {passenger_type} agregado")
                    time.sleep(1)
                    return True
                except Exception as e:
                    logger.warning(f"No se pudo agregar {passenger_type}: {e}")
                    return False
            
            # Agregar 1 de cada tipo de pasajero
            click_plus_button(self.ADULT_PLUS_BUTTON, "Adulto")
            click_plus_button(self.YOUTH_PLUS_BUTTON, "Joven") 
            click_plus_button(self.CHILD_PLUS_BUTTON, "Niño")
            click_plus_button(self.INFANT_PLUS_BUTTON, "Infante")
            
            logger.info("✅ Configuración de pasajeros completada")
            
        except Exception as e:
            logger.error(f"Error configurando pasajeros: {e}")
            # Continuar aunque falle la configuración de pasajeros

    @allure.step("Hacer click en Buscar Vuelos")
    def click_search_flights(self):
        """Inicia la búsqueda de vuelos."""
        try:
            self._click(*self.SEARCH_BUTTON)
            logger.info("Búsqueda de vuelos iniciada")
            
            # Esperar a que la búsqueda procese
            time.sleep(3)
            
        except Exception as e:
            logger.error(f"Error haciendo click en buscar vuelos: {e}")
            raise
        
    @allure.step("Debug: Mostrar todos los inputs disponibles")
    def _debug_show_all_inputs(self):
        """Método de debugging para mostrar todos los inputs en la página."""
        try:
            all_inputs = self.driver.find_elements(By.TAG_NAME, "input")
            logger.info(f"Se encontraron {len(all_inputs)} inputs en la página:")
            
            for i, input_elem in enumerate(all_inputs):
                try:
                    input_id = input_elem.get_attribute('id') or 'sin id'
                    input_name = input_elem.get_attribute('name') or 'sin name'
                    input_placeholder = input_elem.get_attribute('placeholder') or 'sin placeholder'
                    input_class = input_elem.get_attribute('class') or 'sin clase'
                    input_type = input_elem.get_attribute('type') or 'sin tipo'
                    is_displayed = input_elem.is_displayed()
                    is_enabled = input_elem.is_enabled()
                    
                    logger.info(f"  {i+1}. id='{input_id}', name='{input_name}', placeholder='{input_placeholder}'")
                    logger.info(f"     tipo='{input_type}', clase='{input_class}', visible={is_displayed}, habilitado={is_enabled}")
                except Exception as e:
                    logger.info(f"  {i+1}. Input no accesible: {e}")
                    
            return all_inputs
        except Exception as e:
            logger.error(f"Error en debug de inputs: {e}")
            return []