# tests/test_menu.py
import time
import pytest
from playwright.sync_api import Page, expect
from pages.register_page import RegisterPage
from pages.login_page import LoginPage
from pages.menu_page import MenuPage

BASE_URL = "http://localhost:5000"

def unique_email(prefix="user"):
    return f"{prefix}_{int(time.time() * 1000)}@pizza.com"

def register_and_login(page, prefix):
    email = unique_email(prefix)
    RegisterPage(page).register("Test User", email, "senha123")
    LoginPage(page).login(email, "senha123")
    return email

class TestMenu:

    def test_ct05_exibir_catalogo(self, page: Page):
        """CT-05: Catálogo exibe todas as pizzas"""
        register_and_login(page, "ct05")
        MenuPage(page).navigate()
        for pizza in ["Calabresa", "Frango com Catupiry", "Portuguesa", "Marguerita"]:
            expect(page.get_by_text(pizza)).to_be_visible()

    def test_ct06_buscar_pizza_por_nome(self, page: Page):
        """CT-06: Busca por nome filtra corretamente"""
        register_and_login(page, "ct06")
        menu = MenuPage(page)
        menu.navigate()
        menu.search("Calabresa")
        expect(page.get_by_text("Calabresa")).to_be_visible()
        expect(page.get_by_text("Portuguesa")).not_to_be_visible()

    def test_ct07_filtrar_categoria_veggie(self, page: Page):
        """CT-07: Filtro por categoria Veggie"""
        register_and_login(page, "ct07")
        menu = MenuPage(page)
        menu.navigate()
        menu.filter_category("veggie")
        items = page.locator(".pizza-card")
        count = items.count()
        assert count > 0
        for i in range(count):
            expect(items.nth(i).locator(".category-badge")).to_have_text("Veggie")

    def test_ct08_ordenar_preco_crescente(self, page: Page):
        """CT-08: Ordenação por preço crescente"""
        register_and_login(page, "ct08")
        menu = MenuPage(page)
        menu.navigate()
        menu.sort_by("price_asc")
        prices = menu.get_pizza_prices()
        assert prices == sorted(prices), "Preços não estão em ordem crescente"

    def test_ct09_limpar_filtros(self, page: Page):
        """CT-09: Botão limpar filtros restaura lista completa"""
        register_and_login(page, "ct09")
        menu = MenuPage(page)
        menu.navigate()
        menu.search("Calabresa")
        menu.clear_filters()
        for pizza in ["Calabresa", "Frango com Catupiry", "Portuguesa", "Marguerita"]:
            expect(page.get_by_text(pizza)).to_be_visible()
