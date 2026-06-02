# ============================================================
# Testes E2E - Sistema de E-commerce de Pizza
# Ferramenta: Playwright (Python)
# Baseado no Plano de Testes (Plano_de_Testes_E2E.pdf)
# ============================================================

import pytest
import time
from playwright.sync_api import Page, expect

BASE_URL = "http://localhost:5000"


# ------------------------------------------------------------
# Helpers
# ------------------------------------------------------------

def register_user(page: Page, name: str, email: str, password: str):
    page.goto(f"{BASE_URL}/register")
    page.fill('[name="name"]', name)
    page.fill('[name="email"]', email)
    page.fill('[name="password"]', password)
    page.click('[type="submit"]')
    page.wait_for_url(f"{BASE_URL}/")


def login_user(page: Page, email: str, password: str):
    page.goto(f"{BASE_URL}/")
    page.fill('[name="email"]', email)
    page.fill('[name="password"]', password)
    page.click('[type="submit"]')
    page.wait_for_url(f"{BASE_URL}/menu")


def register_and_login(page: Page, name: str, email: str, password: str):
    register_user(page, name, email, password)
    login_user(page, email, password)


def unique_email(prefix="user"):
    return f"{prefix}_{int(time.time() * 1000)}@pizza.com"


# ============================================================
# AUTH
# ============================================================

class TestAuth:

    # CT-01 - Cadastro de novo usuário
    def test_ct01_cadastro_novo_usuario(self, page: Page):
        email = unique_email("ct01")
        register_user(page, "Novo Usuario", email, "senha123")
        expect(page).to_have_url(f"{BASE_URL}/")

    # CT-02 - Login com credenciais válidas
    def test_ct02_login_credenciais_validas(self, page: Page):
        email = unique_email("ct02")
        register_user(page, "Login User", email, "senha123")
        login_user(page, email, "senha123")
        expect(page).to_have_url(f"{BASE_URL}/menu")

    # CT-03 - Rota /menu redireciona para login se não autenticado
    def test_ct03_rota_menu_redireciona_sem_auth(self, page: Page):
        page.goto(f"{BASE_URL}/menu")
        expect(page).to_have_url(f"{BASE_URL}/")

    # CT-04 - Logout
    def test_ct04_logout(self, page: Page):
        email = unique_email("ct04")
        register_and_login(page, "Logout User", email, "senha123")
        page.goto(f"{BASE_URL}/logout")
        expect(page).to_have_url(f"{BASE_URL}/")

        # Garante que não acessa o menu após logout
        page.goto(f"{BASE_URL}/menu")
        expect(page).to_have_url(f"{BASE_URL}/")


# ============================================================
# MENU
# ============================================================

class TestMenu:

    @pytest.fixture(autouse=True)
    def login(self, page: Page):
        email = unique_email("menu")
        register_and_login(page, "Menu User", email, "senha123")

    # CT-05 - Exibir lista de pizzas
    def test_ct05_exibir_catalogo_pizzas(self, page: Page):
        page.goto(f"{BASE_URL}/menu")
        for pizza in ["Calabresa", "Frango com Catupiry", "Portuguesa", "Marguerita"]:
            expect(page.get_by_text(pizza)).to_be_visible()

    # CT-06 - Buscar pizza por nome
    def test_ct06_buscar_pizza_por_nome(self, page: Page):
        page.goto(f"{BASE_URL}/menu")
        page.fill('[name="search"]', "Calabresa")
        expect(page.get_by_text("Calabresa")).to_be_visible()
        expect(page.get_by_text("Portuguesa")).not_to_be_visible()

    # CT-07 - Filtrar por categoria Veggie
    def test_ct07_filtrar_por_categoria_veggie(self, page: Page):
        page.goto(f"{BASE_URL}/menu")
        page.click('[data-category="veggie"]')
        items = page.locator(".pizza-card")
        count = items.count()
        assert count > 0
        for i in range(count):
            expect(items.nth(i).locator(".category-badge")).to_have_text("Veggie")

    # CT-08 - Ordenar por preço crescente
    def test_ct08_ordenar_por_preco_crescente(self, page: Page):
        page.goto(f"{BASE_URL}/menu")
        page.select_option('[name="sort"]', "price_asc")
        page.wait_for_load_state("domcontentloaded")
        page.wait_for_selector(".pizza-price")
        prices_text = page.locator(".pizza-price").all_text_contents()
        prices = [float(p.replace("R$", "").replace(",", ".").strip()) for p in prices_text]
        assert prices == sorted(prices), "Preços não estão em ordem crescente"

    # CT-09 - Limpar filtros
    def test_ct09_limpar_filtros(self, page: Page):
        page.goto(f"{BASE_URL}/menu")
        page.fill('[name="search"]', "Calabresa")
        page.click('[data-testid="clear-filters"]')
        for pizza in ["Calabresa", "Frango com Catupiry", "Portuguesa", "Marguerita"]:
            expect(page.get_by_text(pizza)).to_be_visible()


# ============================================================
# CARRINHO
# ============================================================

class TestCarrinho:

    @pytest.fixture(autouse=True)
    def login(self, page: Page):
        email = unique_email("cart")
        register_and_login(page, "Cart User", email, "senha123")

    # CT-10 - Adicionar pizza ao carrinho
    def test_ct10_adicionar_pizza_ao_carrinho(self, page: Page):
        page.goto(f"{BASE_URL}/add-to-cart/1")
        page.goto(f"{BASE_URL}/cart")
        expect(page.get_by_text("Calabresa")).to_be_visible()

    # CT-11 - Aumentar quantidade de item
    def test_ct11_aumentar_quantidade(self, page: Page):
        page.goto(f"{BASE_URL}/add-to-cart/1")
        page.goto(f"{BASE_URL}/add-to-cart/1")
        page.goto(f"{BASE_URL}/cart")
        expect(page.locator('[data-testid="quantity-calabresa"]')).to_have_text("2")

    # CT-12 - Remover item do carrinho
    def test_ct12_remover_item_carrinho(self, page: Page):
        page.goto(f"{BASE_URL}/add-to-cart/1")
        page.goto(f"{BASE_URL}/cart")
        page.click('[data-testid="remove-calabresa"]')
        expect(page.get_by_text("Calabresa")).not_to_be_visible()

    # CT-13 - Carrinho persiste ao recarregar
    def test_ct13_carrinho_persiste_reload(self, page: Page):
        page.goto(f"{BASE_URL}/add-to-cart/1")
        page.goto(f"{BASE_URL}/cart")
        expect(page.get_by_text("Calabresa")).to_be_visible()
        page.reload()
        expect(page.get_by_text("Calabresa")).to_be_visible()

    # CT-21 - Sessão persiste ao recarregar
    def test_ct21_sessao_persiste_reload(self, page: Page):
        page.goto(f"{BASE_URL}/menu")
        page.reload()
        expect(page).to_have_url(f"{BASE_URL}/menu")

    # CT-22 - /cart redireciona para login se não autenticado
    def test_ct22_cart_redireciona_sem_auth(self, page: Page):
        page.goto(f"{BASE_URL}/logout")
        page.goto(f"{BASE_URL}/cart")
        expect(page).to_have_url(f"{BASE_URL}/")

    # CT-23 - /history redireciona para login se não autenticado
    def test_ct23_history_redireciona_sem_auth(self, page: Page):
        page.goto(f"{BASE_URL}/logout")
        page.goto(f"{BASE_URL}/history")
        expect(page).to_have_url(f"{BASE_URL}/")


# ============================================================
# PAGAMENTO
# ============================================================

class TestPagamento:

    @pytest.fixture(autouse=True)
    def login_e_adiciona_item(self, page: Page):
        email = unique_email("pay")
        register_and_login(page, "Pay User", email, "senha123")
        page.goto(f"{BASE_URL}/add-to-cart/1")
        page.goto(f"{BASE_URL}/cart")

    # CT-14 - Pagamento com cartão de crédito
    def test_ct14_pagamento_cartao_credito(self, page: Page):
        page.click('[data-testid="checkout-btn"]')
        page.click('[data-testid="payment-credit-card"]')
        page.fill('[name="card_number"]', "4111111111111111")
        page.fill('[name="card_name"]', "Teste Usuario")
        page.fill('[name="card_expiry"]', "12/28")
        page.fill('[name="card_cvv"]', "123")
        page.click('[data-testid="confirm-payment"]')
        expect(page.get_by_text("pedido confirmado")).to_be_visible(timeout=5000)

    # CT-15 - Pagamento via PIX
    def test_ct15_pagamento_pix(self, page: Page):
        page.click('[data-testid="checkout-btn"]')
        page.click('[data-testid="payment-pix"]')
        expect(page.locator('[data-testid="pix-qrcode"]')).to_be_visible()
        page.click('[data-testid="confirm-pix"]')
        expect(page.get_by_text("pedido confirmado")).to_be_visible(timeout=5000)

    # CT-16 - Confirmar pedido e esvaziar carrinho
    def test_ct16_confirmar_pedido_esvazia_carrinho(self, page: Page):
        page.click('[data-testid="checkout-btn"]')
        page.click('[data-testid="payment-pix"]')
        page.click('[data-testid="confirm-pix"]')
        page.goto(f"{BASE_URL}/cart")
        expect(page.get_by_text("carrinho vazio")).to_be_visible()


# ============================================================
# HISTÓRICO
# ============================================================

class TestHistorico:

    @pytest.fixture(autouse=True)
    def login_e_faz_pedido(self, page: Page):
        email = unique_email("hist")
        register_and_login(page, "History User", email, "senha123")
        page.goto(f"{BASE_URL}/add-to-cart/2")
        page.goto(f"{BASE_URL}/cart")
        page.click('[data-testid="checkout-btn"]')
        page.click('[data-testid="payment-pix"]')
        page.click('[data-testid="confirm-pix"]')

    # CT-17 - Visualizar histórico de pedidos
    def test_ct17_visualizar_historico(self, page: Page):
        page.goto(f"{BASE_URL}/history")
        orders = page.locator('[data-testid="order-item"]')
        expect(orders).to_have_count(1)

    # CT-18 - Pedido mais recente aparece primeiro
    def test_ct18_pedido_mais_recente_primeiro(self, page: Page):
        page.goto(f"{BASE_URL}/add-to-cart/3")
        page.goto(f"{BASE_URL}/cart")
        page.click('[data-testid="checkout-btn"]')
        page.click('[data-testid="payment-pix"]')
        page.click('[data-testid="confirm-pix"]')

        page.goto(f"{BASE_URL}/history")
        orders = page.locator('[data-testid="order-item"]')
        expect(orders).to_have_count(2)
        expect(orders.first.get_by_text("Portuguesa")).to_be_visible()

    # CT-19 - Limpar histórico
    def test_ct19_limpar_historico(self, page: Page):
        page.goto(f"{BASE_URL}/history")
        page.click('[data-testid="clear-history"]')
        orders = page.locator('[data-testid="order-item"]')
        expect(orders).to_have_count(0)


# ============================================================
# FLUXO COMPLETO
# ============================================================

class TestFluxoCompleto:

    # CT-20 - Fluxo: cadastro → pedido → histórico
    def test_ct20_fluxo_completo(self, page: Page):
        email = unique_email("fluxo")

        # 1. Cadastro
        page.goto(f"{BASE_URL}/register")
        page.fill('[name="name"]', "Fluxo User")
        page.fill('[name="email"]', email)
        page.fill('[name="password"]', "senha123")
        page.click('[type="submit"]')
        expect(page).to_have_url(f"{BASE_URL}/")

        # 2. Login
        page.fill('[name="email"]', email)
        page.fill('[name="password"]', "senha123")
        page.click('[type="submit"]')
        expect(page).to_have_url(f"{BASE_URL}/menu")

        # 3. Menu visível
        expect(page.get_by_text("Calabresa")).to_be_visible()

        # 4. Adiciona ao carrinho
        page.goto(f"{BASE_URL}/add-to-cart/1")
        page.goto(f"{BASE_URL}/cart")
        expect(page.get_by_text("Calabresa")).to_be_visible()

        # 5. Pagamento
        page.click('[data-testid="checkout-btn"]')
        page.click('[data-testid="payment-pix"]')
        page.click('[data-testid="confirm-pix"]')
        expect(page.get_by_text("pedido confirmado")).to_be_visible(timeout=5000)

        # 6. Histórico
        page.goto(f"{BASE_URL}/history")
        orders = page.locator('[data-testid="order-item"]')
        expect(orders).to_have_count(1)
        expect(orders.first.get_by_text("Calabresa")).to_be_visible()
