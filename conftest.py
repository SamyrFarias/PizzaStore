# conftest.py
import pytest
import time
from playwright.sync_api import sync_playwright

BASE_URL = "http://localhost:5000"

@pytest.fixture(scope="function")
def page():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=600)
        context = browser.new_context()
        page = context.new_page()
        yield page
        context.close()
        browser.close()

def unique_email(prefix="user"):
    return f"{prefix}_{int(time.time() * 1000)}@pizza.com"
