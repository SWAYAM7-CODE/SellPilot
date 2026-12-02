import threading
from werkzeug.serving import make_server
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def test_login_journey_in_chrome(app, browser):
    server = make_server('127.0.0.1', 0, app)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        browser.get(f'http://127.0.0.1:{server.server_port}/login')
        browser.find_element(By.NAME, 'email').send_keys('demo@sellpilot.local')
        browser.find_element(By.NAME, 'password').send_keys('DemoPass123')
        browser.find_element(By.CSS_SELECTOR, 'button[type=submit]').click()
        WebDriverWait(browser, 8).until(EC.text_to_be_present_in_element((By.TAG_NAME, 'body'), 'Cart Products'))
        assert 'Cart Products' in browser.page_source
    finally:
        server.shutdown()
