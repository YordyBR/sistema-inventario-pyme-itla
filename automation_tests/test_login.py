import pytest
from selenium.webdriver.common.by import By
import time

def test_login_exitoso_admin(browser, base_url, test_data):
    """CP-001: Login exitoso con usuario admin"""
    print("\n Probando login con admin...")
    

    browser.get(base_url)
    

    browser.find_element(By.NAME, "usuario").send_keys(test_data["usuario_admin"])
    browser.find_element(By.NAME, "password").send_keys(test_data["password_admin"])
    

    browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    

    time.sleep(2)
    

    current_url = browser.current_url
    assert ("productos" in current_url or "dashboard" in current_url), f"URL actual: {current_url}"
    print(" Login admin exitoso")

def test_login_exitoso_itla(browser, base_url, test_data):
    """CP-002: Login exitoso con usuario itla"""
    print("\n Probando login con itla...")
    
    browser.get(base_url)
    
    browser.find_element(By.NAME, "usuario").send_keys(test_data["usuario_itla"])
    browser.find_element(By.NAME, "password").send_keys(test_data["password_itla"])
    browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    
    time.sleep(2)
    
    current_url = browser.current_url
    assert ("productos" in current_url or "dashboard" in current_url), f"URL actual: {current_url}"
    print(" Login itla exitoso")

def test_login_fallido(browser, base_url):
    """CP-003: Login con credenciales incorrectas"""
    print("\n Probando login con credenciales incorrectas...")
    
    browser.get(base_url)
    
    browser.find_element(By.NAME, "usuario").send_keys("usuario_malo")
    browser.find_element(By.NAME, "password").send_keys("password_malo")
    browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    
    time.sleep(1)
    

    assert base_url in browser.current_url, "Debería permanecer en login"
    print(" Login incorrecto rechazado correctamente")

def test_campos_vacios(browser, base_url):
    """CP-004: Login con campos vacíos"""
    print("\n Probando login con campos vacíos...")
    
    browser.get(base_url)
    
   
    browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    
    
    assert base_url in browser.current_url, "Debería permanecer en login"
    print(" Validación de campos vacíos funciona")

@pytest.mark.parametrize("usuario,password", [
    ("admin", "wrong_password"),
    ("wrong_user", "pyme2024"),
    ("", "pyme2024"),
    ("admin", ""),
])
def test_login_variaciones(browser, base_url, usuario, password):
    """CP-005: Pruebas parametrizadas de diferentes combinaciones incorrectas"""
    print(f"\n Probando: usuario='{usuario}', password='{password}'")
    
    browser.get(base_url)
    
    if usuario:
        browser.find_element(By.NAME, "usuario").send_keys(usuario)
    if password:
        browser.find_element(By.NAME, "password").send_keys(password)
        
    browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    time.sleep(1)
    

    assert base_url in browser.current_url
    print(" Combinación incorrecta rechazada")