import pytest
import allure
from pages.home_page import HomePage
from pages.select_flight_page import SelectFlightPage
from pages.passengers_page import PassengersPage
from pages.services_page import ServicesPage
from pages.seatmap_page import SeatmapPage
from pages.payments_page import PaymentsPage
from utils.logger import logger
import time
@allure.epic("Booking Flows")
@pytest.mark.usefixtures("driver", "base_url", "environment_name") #Uso de fixtures de conftest.py

class TestBookingFlows:
    
    # --- Caso Automatizado 1: Realizar booking One Way (Solo ida)
    @allure.story("Caso 1: Booking One-way (Ida) con pago rechazado")
    @pytest.mark.booking
    @pytest.mark.parametrize("origin, destination", [("BOG", "MED")]) # Data-driven
    def test_case_1_one_way_booking(self, driver, base_url, origin, destination):
        logger.info("Iniciando test_case_1_one_way_booking")
        
        home_page = HomePage(driver, base_url)
        
        # 1. Home 
        with allure.step("1. Home: Configurar ruta, 1 pasajero de cada tipo (One Way)"):
            home_page.navigate()
            #Esperar despues de navegar
            time.sleep(5)
            logger.info("Página cargada completamente")
            home_page._debug_show_all_inputs()
            # Cambiar idioma primero
            home_page.select_language("English")
            # Implementar select_pos()
            home_page.select_trip_type("One-way")
            home_page.select_route(origin, destination)
            # Configurar pasajeros (1 de cada tipo)
            home_page.add_passengers()
            driver.save_screenshot("06_before_search.png")
            home_page.click_search_flights()
            logger.info("✅ Búsqueda de vuelos completada")
        
        # Select flight
        select_flight_page = SelectFlightPage(driver, base_url)
        with allure.step("2. Select Flight: Selecciona tarifa Basic"):
            select_flight_page._validate_url("select-flight") #Asercion
            select_flight_page.select_fare("Basic")
            #El metodo select_fare incluye el click para continuar
        
        # Passengers
        passenger_page = PassengersPage(driver, base_url)
        with allure.step("3. Passengers: Ingresar la informacion de los pasajeros Fake "):
            passenger_page._validate_url("passengers") #Asercion
            passenger_page.enter_passenger_info()
            
        #services
        services_page = ServicesPage(driver, base_url)
        with allure.step("4. Services: No seleccionar ninguno"): 
            services_page._validate_url("services")
            services_page.skip_services()
            
        # Seatmap
        seatmap_page = SeatmapPage(driver, base_url)
        with allure ("5. Seatmap: Seleccionar asiento Economy"):
            seatmap_page._validate_url("seatmap")
            seatmap_page.select_economy_seat()
            seatmap_page._click(*seatmap_page.CONTINUE_BUTTON)
            
        #Payments
        payments_page = PaymentsPage(driver, base_url)
        with allure("6. Payment: realiza el pago con la tajeta utilizando informacion fake"):
            payments_page._validate_url("payments")
            payments_page.pay_with_fake_card()
            
            ##Validacion Final (Aunque el pago sea rechazado es el fin del flujo)
            ## payment_page.valiate_payment_rejection() # Opcional si el situie lo permite de forma rapida
            allure.attach("Flujo de Booking One-way Finalizado. Pago simaldo enviado", name="Resultado Flujo",
            attachment_type=allure.attachment_type.TEXT)
            logger.info("test_case_1_one_way_booking_finalizado")
            
        # -- Caso Automatizado 2: Realizar booking Round-trip (Ida-Vuelta)
        @allure.story("Caso 2: Booking Round-trip (Ida y vuelta)  sin enviar pago")
        @pytest.mark.booking
        @pytest.mark.parametrize("origin, destination", [("BOG", "MED")])
        def test_case_2_round_trip_booking(self, driver, base_url, origin, destination):
            logger.info("Iniciado test_case_2_round_trip_booking")
            
            home_page = HomePage(driver, base_url)
            
            #Home
            with allure.step("1. Home: Configurar ruta, 1 pasajero de cada tupo (Round-Trip)"):
                home_page.navigate()
                home_page.select_language("English")
                home_page.select_trip_type("Round-trip")
                home_page.select_route(origin,destination)
                home_page.add_passengers()
                home_page.click_search_flights()
                
            #Select flight
            select_flight_page = SelectFlightPage(driver,base_url)
            with allure.step("2. Select flight: seleccionar tarifa Basic (Ida) y flex (Vuelta)"):
                select_flight_page._validate_url("select-flight")
                
                #Selección de Ida (Basic)
                select_flight_page.select_fare("Basic")
                
                #Seleccion de vuelta Flex
                select_flight_page.select_fare("Flex")
                
            #Pasajeros
            passenger_page =PassengersPage(driver,base_url)
            with allure.step("3. Passengers: Ingresar la informcion de los pasajeros fake"):
                passenger_page._validate_url("passengers")
                passenger_page.enter_passenger_info()
                
            #Services
            services_page = ServicesPage(driver,base_url)
            with allure.step("4. Services: Seleccionar Avianca Lounges o alternativo"):
                services_page._validate_url("services")
                services_page.select_lounge_or_any()
                
            #seatmap
            seatmap_page = SeatmapPage(driver,base_url)
            with allure.step("5. Seatmap: seleccionar los asientos "):
                seatmap_page._validate_url("seatmap")
                seatmap_page.select_mixed_seats()
                seatmap_page._click(*seatmap_page.CONTINUE_BUTTON)
                
            #Payments
            payments_page = PaymentsPage(driver,base_url)
            with allure.step("6. Payments: Realizar el pago con la tarjeta fake, pero no enviarla"):
                payments_page._validate_url("payments")
                payments_page.fill_payment_info_only()
                
                #Aserción final del caso
                assert driver.find_element(*payments_page.PAY_BUTTON).is_displayed(), "Fallo: El boton de pago debe estar visible."
                allure.attach("Flujo de Booking Round-trip finalizado. pago llenado, No enviado", name="Resultado flujo",
                attachment_type=allure.attachment_type.TEXT)
                logger.info("test_caso_2_rpund_trip_booking finalizado. ")