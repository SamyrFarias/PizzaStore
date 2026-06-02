from playwright.sync_api import sync_playwright

BASE_URL = "http://localhost:5000"

def test_catalog():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # Registrar e fazer login antes de acessar /menu
        page.goto(f"{BASE_URL}/register")
        page.fill('[name="name"]', "Catalog User")
        page.fill('[name="email"]', "catalog_test@pizza.com")
        page.fill('[name="password"]', "senha123")
        page.click('[type="submit"]')

        page.goto(f"{BASE_URL}/")
        page.fill('[name="email"]', "catalog_test@pizza.com")
        page.fill('[name="password"]', "senha123")
        page.click('[type="submit"]')
        page.wait_for_url(f"{BASE_URL}/menu")

        titulo = page.locator("h1").inner_text()
        assert "Catálogo de Pizzas" in titulo, f"Título encontrado: '{titulo}'"

        print("CT-05 PASSOU")
        browser.close()

if __name__ == "__main__":
    test_catalog()
