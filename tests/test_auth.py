# tests/test_auth.py
import time
import pytest
from playwright.sync_api import Page, expect
from pages.register_page import RegisterPage
from pages.login_page import LoginPage

BASE_URL = "http://localhost:5000"

def unique_email(prefix="user"):
    return f"{prefix}_{int(time.time() * 1000)}@pizza.com"

class TestAuth:

    def test_ct01_cadastro_novo_usuario(self, page: Page):
        """CT-01: Cadastro de novo usuário"""
        email = unique_email("ct01")
        RegisterPage(page).register("Novo Usuario", email, "senha123")
        expect(page).to_have_url(f"{BASE_URL}/")

    def test_ct02_login_credenciais_validas(self, page: Page):
        """CT-02: Login com credenciais válidas"""
        email = unique_email("ct02")
        RegisterPage(page).register("Login User", email, "senha123")
        LoginPage(page).login(email, "senha123")
        expect(page).to_have_url(f"{BASE_URL}/menu")

    def test_ct03_rota_menu_redireciona_sem_auth(self, page: Page):
        """CT-03: /menu redireciona para login sem autenticação"""
        page.goto(f"{BASE_URL}/menu")
        expect(page).to_have_url(f"{BASE_URL}/")

    def test_ct04_logout(self, page: Page):
        """CT-04: Logout funciona e bloqueia acesso posterior"""
        email = unique_email("ct04")
        RegisterPage(page).register("Logout User", email, "senha123")
        LoginPage(page).login(email, "senha123")
        page.goto(f"{BASE_URL}/logout")
        expect(page).to_have_url(f"{BASE_URL}/")
        page.goto(f"{BASE_URL}/menu")
        expect(page).to_have_url(f"{BASE_URL}/")
