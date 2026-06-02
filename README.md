# Automação de Testes — Pizza Store
## Estrutura (Page Object Model)

```
automation/
├── conftest.py          # Fixture global do Playwright
├── pytest.ini           # Configuração do pytest
├── pages/
│   ├── login_page.py
│   ├── register_page.py
│   ├── menu_page.py
│   ├── cart_page.py
│   ├── checkout_page.py
│   └── history_page.py
└── tests/
    ├── test_auth.py       # CT-01 a CT-04
    ├── test_menu.py       # CT-05 a CT-09
    ├── test_cart.py       # CT-10 a CT-13, CT-21 a CT-23
    ├── test_payment.py    # CT-14 a CT-16
    ├── test_history.py    # CT-17 a CT-19
    └── test_e2e.py        # CT-20, CT-24, CT-25
```

## Instalação

```bash
pip install flask playwright pytest
playwright install chromium
```

## Como rodar

```bash
# 1. Suba o servidor Flask
python app.py

# 2. Em outro terminal, dentro da pasta automation/
pytest                        # todos os testes
pytest tests/test_auth.py     # só auth
pytest -k "ct01"              # teste específico
pytest --headed               # com browser visível
```
