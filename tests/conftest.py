import os
from pathlib import Path
import pytest
from app import create_app

@pytest.fixture
def app(tmp_path):
    app=create_app({'TESTING': True, 'DATABASE': str(tmp_path/'test.db'), 'SECRET_KEY':'test'})
    return app

@pytest.fixture
def client(app): return app.test_client()

@pytest.fixture
def logged_in(client):
    client.post('/login', data={'email':'demo@sellpilot.local','password':'DemoPass123'})
    return client


@pytest.fixture
def browser():
    """Opt-in Chrome fixture for browser tests: RUN_SELENIUM=1 pytest -m selenium."""
    if os.getenv('RUN_SELENIUM') != '1':
        pytest.skip('Set RUN_SELENIUM=1 to run Chrome WebDriver tests.')
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    options = Options(); options.add_argument('--headless=new'); options.add_argument('--no-sandbox'); options.add_argument('--window-size=1440,900')
    driver = webdriver.Chrome(options=options)
    yield driver
    driver.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == 'call' and report.failed and 'browser' in item.fixturenames:
        browser = item.funcargs.get('browser')
        if browser:
            folder = Path(__file__).resolve().parent.parent / 'screenshots'
            folder.mkdir(exist_ok=True)
            browser.save_screenshot(str(folder / f'{item.name}.png'))
