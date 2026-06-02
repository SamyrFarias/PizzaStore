# tests/test_cart.py
import time
import pytest
from playwright.sync_api import Page, expect
from pages.register_page import RegisterPage
from pages.login_page import LoginPage
from pages.menu_page import MenuPage
from pages.cart_page import CartPage

BASE_URL = "http://localhost:5000"

def unique_email(prefix="user"):
    return f"{prefix}_{int(time.time() * 1000)}@pizza.com"

def register_and_login(page, prefix):
    email = unique_email(prefix)
    RegisterPage(page).register("Test User", email, "senha123")
    LoginPage(page).login(email, "senha123")

class TestCart:

    def test_ct10_adicionar_pizza_ao_carrinho(self, page: Page):
        """CT-10: Adicionar pizza ao carrinho"""
        register_and_login(page, "ct10")
        MenuPage(page).add_to_cart(1)
        CartPage(page).navigate()
        expect(page.get_by_text("Calabresa")).to_be_visible()

    def test_ct11_aumentar_quantidade(self, page: Page):
        """CT-11: Adicionar mesma pizza duas vezes aumenta quantidade"""
        register_and_login(page, "ct11")
        menu = MenuPage(page)
        menu.add_to_cart(1)
        menu.add_to_cart(1)
        CartPage(page).navigate()
        expect(page.locator('[data-testid="quantity-calabresa"]')).to_have_text("2")

    def test_ct12_remover_item_carrinho(self, page: Page):
        """CT-12: Remover item do carrinho"""
        register_and_login(page, "ct12")
        MenuPage(page).add_to_cart(1)
        cart = CartPage(page)
        cart.navigate()
        cart.remove_item("calabresa")
        expect(page.get_by_text("Calabresa")).not_to_be_visible()

    def test_ct13_carrinho_persiste_reload(self, page: Page):
        """CT-13: Carrinho persiste após recarregar (RNF-01)"""
        register_and_login(page, "ct13")
        MenuPage(page).add_to_cart(1)
        CartPage(page).navigate()
        expect(page.get_by_text("Calabresa")).to_be_visible()
        page.reload()
        expect(page.get_by_text("Calabresa")).to_be_visible()

    def test_ct21_sessao_persiste_reload(self, page: Page):
        """CT-21: Sessão persiste após recarregar (RNF-02)"""
        register_and_login(page, "ct21")
        page.goto(f"{BASE_URL}/menu")
        page.reload()
        expect(page).to_have_url(f"{BASE_URL}/menu")

    def test_ct22_cart_redireciona_sem_auth(self, page: Page):
        """CT-22: /cart redireciona sem autenticação (RNF-03)"""
        page.goto(f"{BASE_URL}/cart")
        expect(page).to_have_url(f"{BASE_URL}/")

    def test_ct23_history_redireciona_sem_auth(self, page: Page):
        """CT-23: /history redireciona sem autenticação (RNF-03)"""
        page.goto(f"{BASE_URL}/history")
        expect(page).to_have_url(f"{BASE_URL}/")
