import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

@pytest.fixture
def browser():
    """Configurar navegador Chrome para las pruebas"""
    print("\n Configurando Chrome para pruebas...")
    

    options = Options()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    
    try:
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        driver.implicitly_wait(10)
        
        print(" Chrome configurado correctamente")
        
        yield driver
        
    except Exception as e:
        print(f" Error configurando Chrome: {e}")
        raise
    finally:
        if 'driver' in locals():
            driver.quit()
            print(" Chrome cerrado")

@pytest.fixture
def base_url():
    """URL base del sistema"""
    return "http://127.0.0.1:5000"

@pytest.fixture  
def test_data():
    """Datos de prueba comunes"""
    return {
        "usuario_admin": "admin",
        "password_admin": "pyme2024",
        "usuario_itla": "itla", 
        "password_itla": "2024"
    }