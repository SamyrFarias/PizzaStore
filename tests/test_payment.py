# tests/test_payment.py
import time
import pytest
from playwright.sync_api import Page, expect
from pages.register_page import RegisterPage
from pages.login_page import LoginPage
from pages.menu_page import MenuPage
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage

BASE_URL = "http://localhost:5000"

def unique_email(prefix="user"):
    return f"{prefix}_{int(time.time() * 1000)}@pizza.com"

def setup_with_item(page, prefix):
    email = unique_email(prefix)
    RegisterPage(page).register("Pay User", email, "senha123")
    LoginPage(page).login(email, "senha123")
    MenuPage(page).add_to_cart(1)
    CartPage(page).navigate()

class TestPayment:

    def test_ct14_pagamento_cartao_credito(self, page: Page):
        """CT-14: Pagamento com cartão de crédito"""
        setup_with_item(page, "ct14")
        CartPage(page).checkout()
        CheckoutPage(page).pay_credit_card()
        expect(page.get_by_text("confirmado", exact=False)).to_be_visible(timeout=5000)

    def test_ct15_pagamento_pix(self, page: Page):
        """CT-15: Pagamento via PIX"""
        setup_with_item(page, "ct15")
        CartPage(page).checkout()
        page.click('[data-testid="payment-pix"]')
        expect(page.locator('[data-testid="pix-qrcode"]')).to_be_visible()
        page.click('[data-testid="confirm-pix"]')
        expect(page.get_by_text("confirmado", exact=False)).to_be_visible(timeout=5000)

    def test_ct16_pedido_esvazia_carrinho(self, page: Page):
        """CT-16: Confirmar pedido esvazia carrinho"""
        setup_with_item(page, "ct16")
        CartPage(page).checkout()
        CheckoutPage(page).pay_pix()
        page.goto(f"{BASE_URL}/cart")
        expect(page.get_by_text("vazio", exact=False)).to_be_visible()
