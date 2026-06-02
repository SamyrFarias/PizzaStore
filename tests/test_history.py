# tests/test_history.py
import time
import pytest
from playwright.sync_api import Page, expect
from pages.register_page import RegisterPage
from pages.login_page import LoginPage
from pages.menu_page import MenuPage
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.history_page import HistoryPage

BASE_URL = "http://localhost:5000"

def unique_email(prefix="user"):
    return f"{prefix}_{int(time.time() * 1000)}@pizza.com"

def make_order(page, pizza_id=1):
    MenuPage(page).add_to_cart(pizza_id)
    CartPage(page).navigate()
    CartPage(page).checkout()
    CheckoutPage(page).pay_pix()

class TestHistory:

    @pytest.fixture(autouse=True)
    def setup(self, page: Page):
        email = unique_email("hist")
        RegisterPage(page).register("History User", email, "senha123")
        LoginPage(page).login(email, "senha123")
        make_order(page, pizza_id=2)

    def test_ct17_visualizar_historico(self, page: Page):
        """CT-17: Histórico exibe pedido realizado"""
        hist = HistoryPage(page)
        hist.navigate()
        assert hist.order_count() == 1

    def test_ct18_pedido_recente_primeiro(self, page: Page):
        """CT-18: Pedido mais recente aparece primeiro"""
        make_order(page, pizza_id=3)
        hist = HistoryPage(page)
        hist.navigate()
        assert hist.order_count() == 2
        expect(page.locator('[data-testid="order-item"]').first.get_by_text("Portuguesa")).to_be_visible()

    def test_ct19_limpar_historico(self, page: Page):
        """CT-19: Limpar histórico remove todos os pedidos"""
        hist = HistoryPage(page)
        hist.navigate()
        hist.clear()
        assert hist.order_count() == 0
