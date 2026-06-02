class MenuPage:
    URL = "http://localhost:5000/menu"
    def __init__(self, page): self.page = page
    def navigate(self): self.page.goto(self.URL)
    def search(self, term):
        self.page.fill('[name="search"]', term)
        self.page.wait_for_timeout(800)
    def filter_category(self, category): self.page.click(f'[data-category="{category}"]')
    def sort_by(self, value):
        self.page.select_option('[name="sort"]', value)
        # select_option dispara onchange → window.location.href → navegação
        # aguarda a nova página carregar antes de tentar ler elementos
        self.page.wait_for_load_state("domcontentloaded")
    def clear_filters(self): self.page.click('[data-testid="clear-filters"]')
    def add_to_cart(self, pizza_id): self.page.goto(f"http://localhost:5000/add-to-cart/{pizza_id}")
    def get_pizza_prices(self):
        self.page.wait_for_selector(".pizza-price")
        texts = self.page.locator(".pizza-price").all_text_contents()
        return [float(t.replace("R$", "").replace(",", ".").strip()) for t in texts]
