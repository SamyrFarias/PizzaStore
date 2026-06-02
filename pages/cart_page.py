class CartPage:
    URL = "http://localhost:5000/cart"
    def __init__(self, page): self.page = page
    def navigate(self): self.page.goto(self.URL)
    def checkout(self): self.page.click('[data-testid="checkout-btn"]')
    def remove_item(self, slug): self.page.click(f'[data-testid="remove-{slug}"]')
    def get_quantity(self, slug): return self.page.locator(f'[data-testid="quantity-{slug}"]').inner_text()
