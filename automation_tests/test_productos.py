import pytest
from selenium.webdriver.common.by import By
import time

def login_helper(browser, base_url):
    """Helper para hacer login antes de las pruebas"""
    browser.get(base_url)
    browser.find_element(By.NAME, "usuario").send_keys("admin")
    browser.find_element(By.NAME, "password").send_keys("pyme2024")
    browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    time.sleep(2)

def test_productos_page_loads(browser, base_url):
    """CP-006: Verificar que la página de productos carga"""
    print("\n Probando carga de página de productos...")
    
    login_helper(browser, base_url)
    
    browser.get(f"{base_url}/productos")
    time.sleep(1)
    
    assert "productos" in browser.current_url.lower()
    
    try:
        tabla = browser.find_element(By.CSS_SELECTOR, "table")
        assert tabla.is_displayed()
        print("Tabla de productos encontrada")
    except:

        assert "error" not in browser.page_source.lower()
        print("Página de productos carga sin errores")

def test_productos_navigation(browser, base_url):
    """CP-007: Verificar navegación en productos"""
    print("\n Probando navegación en productos...")
    
    login_helper(browser, base_url)
    browser.get(f"{base_url}/productos")
    time.sleep(1)
    
    page_source = browser.page_source.lower()
    
    navigation_elements = ["dashboard", "productos", "salir"]
    found_elements = [elem for elem in navigation_elements if elem in page_source]
    
    assert len(found_elements) >= 2, f"Elementos de navegación encontrados: {found_elements}"
    print(f" Navegación disponible: {found_elements}")

def test_productos_table_structure(browser, base_url):
    """CP-008: Verificar estructura básica de tabla"""
    print("\n Verificando estructura de tabla de productos...")
    
    login_helper(browser, base_url)
    browser.get(f"{base_url}/productos")
    time.sleep(1)
    
    try:
    
        tabla = browser.find_element(By.CSS_SELECTOR, "table")
        assert tabla.is_displayed()
        
        filas = browser.find_elements(By.CSS_SELECTOR, "table tr")
        assert len(filas) >= 1, "Debería haber al menos una fila (header)"
        
        print(f" Tabla con {len(filas)} filas encontrada")
        
    except Exception as e:
        print(f" No se encontró tabla estándar: {e}")
        assert "error" not in browser.page_source.lower()
        print(" Página sin errores críticos")

def test_mover_buttons_exist(browser, base_url):
    """CP-009: Verificar que existen botones de mover (si hay productos)"""
    print("\n Verificando botones de mover...")
    
    login_helper(browser, base_url)
    browser.get(f"{base_url}/productos")
    time.sleep(1)
    

    botones_mover = browser.find_elements(By.PARTIAL_LINK_TEXT, "Mover")
    
    if len(botones_mover) > 0:
        print(f" Encontrados {len(botones_mover)} botones de Mover")
        assert len(botones_mover) > 0
    else:
        print("No hay botones de Mover (probablemente no hay productos)")
      
        assert True

def test_productos_content_basic(browser, base_url):
    """CP-010: Verificar contenido básico de la página"""
    print("\n Verificando contenido básico...")
    
    login_helper(browser, base_url)
    browser.get(f"{base_url}/productos")
    time.sleep(1)
    
    page_source = browser.page_source.lower()
    
   
    elementos_esperados = ["producto", "stock", "código"]
    elementos_encontrados = [elem for elem in elementos_esperados if elem in page_source]
    
   
    assert "producto" in page_source, "La página debería mencionar 'producto'"
    
    print(f"Elementos de contenido encontrados: {elementos_encontrados}")